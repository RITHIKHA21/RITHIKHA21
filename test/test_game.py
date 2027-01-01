import random, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
from game import new_dive, move, svg, STEPS, MAX_AIR

rng = random.Random(1)
s = new_dive(0, rng)
s["items"] = {"4,2": "pearl"}
s = move(s, "right", rng)
assert (s["pip"], s["pearls"], s["best"], s["air"]) == ([4, 2], 1, 1, MAX_AIR - 1)
s["air"], s["items"] = 1, {}
s = move(s, "left", rng)
assert (s["air"], s["pearls"], s["best"]) == (MAX_AIR, 0, 1)
for _ in range(3000):
    s = move(s, rng.choice(list(STEPS)), rng)
    assert 0 < s["air"] <= MAX_AIR and len(s["items"]) == 9 and "," .join(map(str, s["pip"])) not in s["items"]
svg(s)
print("game ok")
