// Pearl Dive: Pip the fish collects pearls, dodges jellyfish and answers bubbles for air.
import * as THREE from 'three';
import { START, breathe, pearl, sting, answer } from './rules.js';

const $ = id => document.getElementById(id);
const box = document.querySelector('.game'), panel = $('panel'), msg = $('msg'), choices = $('choices');

// question, right answer, wrong answer
const QUIZ = [
  ['What does the learning rate control?', 'How big each weight update is', 'How much data there is'],
  ['What does an activation function add?', 'Non-linearity', 'More training data'],
  ['In gradient descent, which way do we step?', 'Against the gradient', 'Along the gradient'],
  ['What is overfitting?', 'Memorising training data, failing on new data', 'A model too simple to learn'],
  ['Why keep a separate test set?', 'To check performance on unseen data', 'To train faster'],
  ['Which one drops when you miss positives?', 'Recall', 'Precision'],
  ['What is an embedding?', 'A vector where similar meanings sit close', 'A compressed image file'],
  ['In RAG, what gets retrieved?', 'Relevant chunks of documents', 'The model weights'],
];

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
const canvas = renderer.domElement;
canvas.tabIndex = 0;
canvas.setAttribute('aria-label', 'Pearl Dive play area, steer with arrow keys');
box.prepend(canvas);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, 1, .1, 50);
camera.position.z = 12;
const light = new THREE.DirectionalLight('#fff', 2);
light.position.set(3, 5, 6);
scene.add(new THREE.HemisphereLight('#e8fbff', '#0a4a5c', 2), light);
const halfH = Math.tan(Math.PI / 8) * 12;
let halfW = halfH;

const mat = (color, extra) => new THREE.MeshStandardMaterial({ color, roughness: .35, ...extra });
function part(parent, geo, material, x = 0, y = 0, z = 0) {
  const m = new THREE.Mesh(geo, material);
  m.position.set(x, y, z);
  parent.add(m);
  return m;
}
const ball = r => new THREE.SphereGeometry(r, 24, 18);
const white = mat('#ffffff'), black = mat('#042a38'), yellow = mat('#ffd23f'), orange = mat('#ff9f45');
function eyes(parent, x, y, z, r) {
  for (const dz of [z, -z]) {
    part(parent, ball(r), white, x, y, dz);
    part(parent, ball(r * .55), black, x + r * .45, y, dz + Math.sign(dz) * r * .6);
  }
}

const pip = new THREE.Group();
part(pip, ball(.55), yellow).scale.set(1.15, 1, .9);
const tail = part(pip, new THREE.ConeGeometry(.38, .6, 20), orange, -.82, 0, 0);
tail.rotation.z = -Math.PI / 2;
part(pip, new THREE.ConeGeometry(.18, .4, 16), orange, -.05, .62, 0);
eyes(pip, .34, .16, .38, .17);
scene.add(pip);

const pearlMat = mat('#fff6e0', { emissive: '#ffe9b0', emissiveIntensity: .45, metalness: .3 });
const jellyMat = mat('#8ef5c9', { transparent: true, opacity: .8, emissive: '#17b890', emissiveIntensity: .35 });
const bubbleMat = mat('#bff6ff', { transparent: true, opacity: .45 });
const mark = document.createElement('canvas');
mark.width = mark.height = 64;
const g = mark.getContext('2d');
g.fillStyle = '#fff'; g.font = '900 52px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('?', 32, 36);
const markMat = new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(mark), depthTest: false });

const kinds = {
  pearl: { r: .25, build: o => part(o, ball(.25), pearlMat) },
  jelly: { r: .42, build: o => {
    part(o, new THREE.SphereGeometry(.5, 24, 14, 0, Math.PI * 2, 0, Math.PI / 2), jellyMat);
    for (const x of [-.3, -.1, .1, .3]) part(o, new THREE.CylinderGeometry(.035, .02, .6, 8), jellyMat, x, -.3, 0);
    for (const x of [-.14, .14]) part(o, ball(.06), black, x, .18, .47);
  } },
  bubble: { r: .45, build: o => { part(o, ball(.45), bubbleMat); const s = new THREE.Sprite(markMat); s.scale.setScalar(.6); o.add(s); } },
};

let state = { ...START }, things = [], playing = false, wait = 0, quiz = 0, visible = false, last = 0, running = false;
const target = new THREE.Vector2(), keys = new Set();
let best = 0;
try { best = +localStorage.getItem('pearl-best') || 0; } catch {} // storage can be blocked
$('best').textContent = best;

const pop = o => window.gsap?.fromTo(o.scale, { x: 1.35, y: .75 }, { x: 1, y: 1, duration: .5, ease: 'elastic.out(1, .4)' });

function spawn() {
  const n = Math.random(), type = n < .58 ? 'pearl' : n < .9 ? 'jelly' : 'bubble';
  const o = new THREE.Group();
  kinds[type].build(o);
  o.position.set(halfW + 1, (Math.random() * 2 - 1) * (halfH - 1.2), 0);
  o.userData = { type, y: o.position.y, seed: Math.random() * 7 };
  scene.add(o);
  things.push(o);
}

function ask(text, buttons) {
  msg.textContent = text;
  choices.replaceChildren(...buttons.map(([label, run]) => {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = label; b.onclick = run;
    b.style.margin = '.3rem';
    return b;
  }));
  panel.hidden = false;
  choices.firstChild.focus({ preventScroll: true });
}
function resume() { panel.hidden = true; playing = true; keys.clear(); canvas.focus({ preventScroll: true }); wake(); }
function begin() {
  things.forEach(o => scene.remove(o));
  things = []; state = { ...START }; target.set(-halfW / 2, 0); pip.position.set(-halfW / 2, 0, 0);
  resume();
}
function question() {
  playing = false;
  const [q, right, wrong] = QUIZ[quiz++ % QUIZ.length];
  const pick = ok => () => { state = answer(state, ok); ask(ok ? 'Correct! Air refilled.' : `Not quite: ${right}.`, [['Keep diving', resume]]); hud(); };
  const options = [[right, pick(true)], [wrong, pick(false)]];
  if (Math.random() < .5) options.reverse();
  ask(q, options);
}
function over() {
  playing = false;
  best = Math.max(best, state.pearls);
  try { localStorage.setItem('pearl-best', best); } catch {}
  $('best').textContent = best;
  ask(`Out of air! You collected ${state.pearls} pearls.`, [['Dive again', begin]]);
}
function hud() { $('score').textContent = state.pearls; $('air').value = state.air; }

function step(dt, t) {
  const v = 8 * dt;
  if (keys.has('arrowleft') || keys.has('a')) target.x -= v;
  if (keys.has('arrowright') || keys.has('d')) target.x += v;
  if (keys.has('arrowup') || keys.has('w')) target.y += v;
  if (keys.has('arrowdown') || keys.has('s')) target.y -= v;
  target.x = THREE.MathUtils.clamp(target.x, -halfW + .8, halfW - .8);
  target.y = THREE.MathUtils.clamp(target.y, -halfH + .8, halfH - 1.4);
  const dy = target.y - pip.position.y;
  pip.position.x += (target.x - pip.position.x) * Math.min(1, dt * 7);
  pip.position.y += dy * Math.min(1, dt * 7);
  pip.rotation.set(0, Math.sin(t * 2) * .2 - .25, THREE.MathUtils.clamp(dy * .3, -.5, .5));
  tail.rotation.y = Math.sin(t * 12) * .5;

  state = breathe(state, dt);
  wait -= dt;
  if (wait <= 0) { spawn(); wait = Math.max(.35, .8 - state.pearls * .008); }
  const speed = 2.6 + Math.min(3, state.pearls * .07);
  for (let i = things.length - 1; i >= 0; i--) {
    const o = things[i], { type, y, seed } = o.userData;
    o.position.x -= speed * dt;
    o.position.y = y + Math.sin(t * 2 + seed) * (type === 'jelly' ? .5 : .15);
    const hit = Math.hypot(o.position.x - pip.position.x, o.position.y - pip.position.y) < kinds[type].r + .5;
    if (!hit && o.position.x > -halfW - 1) continue;
    scene.remove(o); things.splice(i, 1);
    if (!hit) continue;
    pop(pip);
    if (type === 'pearl') state = pearl(state);
    else if (type === 'jelly') state = sting(state);
    else { question(); break; }
  }
  hud();
  if (playing && state.air <= 0) over();
}

function frame(now) {
  const dt = Math.min(.05, (now - last) / 1000);
  last = now;
  if (playing) step(dt, now / 1000);
  renderer.render(scene, camera);
  running = visible && playing;
  window.gamePlaying = running;
  if (running) requestAnimationFrame(frame);
}
function wake() {
  if (running) return;
  running = true; last = performance.now();
  requestAnimationFrame(frame);
}

const aim = e => {
  const b = canvas.getBoundingClientRect();
  target.set(((e.clientX - b.left) / b.width * 2 - 1) * halfW, (1 - (e.clientY - b.top) / b.height * 2) * halfH);
};
canvas.addEventListener('pointermove', aim);
canvas.addEventListener('pointerdown', aim);
const STEER = ['arrowleft', 'arrowright', 'arrowup', 'arrowdown', 'a', 'd', 'w', 's'];
canvas.addEventListener('keydown', e => { const k = e.key.toLowerCase(); if (STEER.includes(k)) { e.preventDefault(); keys.add(k); } });
canvas.addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));
canvas.addEventListener('blur', () => keys.clear());

new ResizeObserver(() => {
  const { width, height } = box.getBoundingClientRect();
  renderer.setSize(width, height, false);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  halfW = halfH * camera.aspect;
  renderer.render(scene, camera);
}).observe(box);
// pause when the game is scrolled out of view
new IntersectionObserver(([e]) => {
  visible = e.isIntersecting;
  if (!visible && playing) { playing = false; ask('Paused', [['Keep diving', resume]]); }
}).observe(box);
choices.firstElementChild.onclick = begin;
