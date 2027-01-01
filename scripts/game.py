"""Pearl Dive inside the README: each issue titled dive|<direction> moves Pip one square."""
import json, os, random, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLS, ROWS, MAX_AIR = 7, 5, 20
STEPS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
ICONS = {"pearl": "⚪", "jelly": "🪼", "bubble": "🫧"}

def place(s, kind, rng):
    free = [f"{c},{r}" for c in range(COLS) for r in range(ROWS) if f"{c},{r}" not in s["items"] and [c, r] != s["pip"]]
    s["items"][rng.choice(free)] = kind

def new_dive(best, rng):
    s = {"pip": [3, 2], "air": MAX_AIR, "pearls": 0, "best": best, "moves": 0, "items": {}, "note": "A fresh dive. Make the first move!"}
    for kind in ["pearl"] * 4 + ["jelly"] * 4 + ["bubble"]:
        place(s, kind, rng)
    return s

def move(s, direction, rng):
    dc, dr = STEPS[direction]
    c, r = s["pip"][0] + dc, s["pip"][1] + dr
    s["moves"] += 1
    if not (0 <= c < COLS and 0 <= r < ROWS):
        s["note"] = "Bonk! That is the edge of the reef."
        return s
    s["pip"] = [c, r]
    s["air"] -= 1
    found = s["items"].pop(f"{c},{r}", None)
    s["note"] = f"Pip swam {direction}."
    if found == "pearl":
        s["pearls"] += 1
        s["best"] = max(s["best"], s["pearls"])
        s["note"] = "A pearl!"
    elif found == "jelly":
        s["air"] -= 4
        s["note"] = "Ouch, a jellyfish! Air lost."
    elif found == "bubble":
        s["air"] = min(MAX_AIR, s["air"] + 8)
        s["note"] = "A bubble! Air restored."
    if found:
        place(s, found, rng)
    if s["air"] <= 0:
        pearls = s["pearls"]
        s = new_dive(s["best"], rng)
        s["note"] = f"Out of air with {pearls} pearls. A new dive begins!"
    return s

def svg(s):
    out = []
    for r in range(ROWS):
        for c in range(COLS):
            x, y = 264 + c * 96, 84 + r * 82
            out.append(f'<rect x="{x}" y="{y}" width="88" height="74" rx="14" fill="#ffffff" opacity=".07"/>')
            icon = "🐠" if [c, r] == s["pip"] else ICONS.get(s["items"].get(f"{c},{r}"))
            if icon:
                out.append(f'<g class="b" style="animation-delay:-{(c + r * 3) % 7 * .4:.1f}s"><text x="{x + 44}" y="{y + 52}" font-size="42" text-anchor="middle">{icon}</text></g>')
    air = max(0, s["air"]) / MAX_AIR
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 540" role="img" aria-label="Pearl Dive board. Pearls {s["pearls"]}, air {s["air"]} of {MAX_AIR}, best {s["best"]}.">
<style>text{{font-family:'Segoe UI',system-ui,sans-serif;font-weight:800;fill:#f2fffb}}.b{{animation:b 2.8s ease-in-out infinite alternate}}@keyframes b{{from{{transform:translateY(4px)}}to{{transform:translateY(-5px)}}}}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b6e86"/><stop offset="1" stop-color="#021a24"/></linearGradient>
<rect width="1200" height="540" rx="22" fill="url(#g)"/>
<text x="40" y="50" font-size="28">PEARLS {s["pearls"]}</text><text x="1160" y="50" font-size="28" text-anchor="end">BEST {s["best"]}</text>
<rect x="400" y="30" width="400" height="22" rx="11" fill="#042a38"/><rect x="400" y="30" width="{400 * air:.0f}" height="22" rx="11" fill="{'#8ef5c9' if air > .3 else '#ff9f45'}"/>
{"".join(out)}
<text x="600" y="524" font-size="22" text-anchor="middle">{s["note"]}</text></svg>'''

def save(s):
    write = lambda path, text: (ROOT / path).write_text(text, encoding="utf-8", newline="\n")
    write("game/state.json", json.dumps(s, indent=1))
    write("assets/board.svg", svg(s))
    # the ?v= number makes GitHub fetch the new picture instead of a cached one
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme, count = re.subn(r"assets/board\.svg\?v=\d+", f"assets/board.svg?v={random.randrange(10**9)}", readme)
    assert count == 1, "README must show the board exactly once"
    write("README.md", readme)

if __name__ == "__main__":
    # issue titles come from strangers: only the four exact commands do anything
    direction = os.environ.get("TITLE", "").removeprefix("dive|")
    path = ROOT / "game/state.json"
    rng = random.Random()
    state = json.loads(path.read_text(encoding="utf-8")) if path.exists() else new_dive(0, rng)
    if direction in STEPS:
        state = move(state, direction, rng)
    save(state)
