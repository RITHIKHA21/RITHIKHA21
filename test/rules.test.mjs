import assert from 'node:assert';
import { START, breathe, pearl, sting, answer } from '../site/rules.js';
assert.equal(breathe(START, 1).air, 96);
assert.equal(breathe(START, 999).air, 0);
assert.deepEqual(pearl(START), { air: 100, pearls: 1 });
assert.equal(sting({ air: 10, pearls: 3 }).air, 0);
assert.equal(answer({ air: 50, pearls: 0 }, true).air, 85);
assert.equal(answer({ air: 50, pearls: 0 }, false).air, 45);
console.log('rules ok');
