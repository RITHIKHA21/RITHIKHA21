"""Daily ocean: banner follows the time of day, plus a creature and a question of the day."""
import datetime as dt
import re
from pathlib import Path

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
ROOT = Path(__file__).resolve().parent.parent

# slot: (from hour, greeting, top colour, middle colour, sun or moon colour, height)
SKIES = [
    (0, "NIGHT DIVE", "#071a33", "#050b1d", "#dfe9ff", 58),
    (5, "SUNRISE DIVE", "#8a3b6e", "#1d1747", "#ffb37a", 82),
    (11, "MIDDAY DIVE", "#0b5f86", "#082a52", "#fff3a8", 52),
    (16, "SUNSET DIVE", "#a5432f", "#2a1250", "#ff7a3d", 86),
    (19, "NIGHT DIVE", "#071a33", "#050b1d", "#dfe9ff", 58),
]

# emoji, creature, true fact, question, answer
CREATURES = [
    ("🐙", "Octopus", "An octopus has three hearts.", "What does the learning rate control?", "How big each weight update is. Too high overshoots, too low crawls."),
    ("🪼", "Jellyfish", "A jellyfish has no brain, only a net of nerves.", "What does an activation function add to a network?", "Non-linearity. Without it, stacked layers collapse into one linear function."),
    ("🐢", "Sea turtle", "Sea turtles can navigate using Earth's magnetic field.", "In gradient descent, which way do we step?", "Against the gradient, the direction that lowers the loss."),
    ("🐡", "Pufferfish", "A pufferfish inflates by gulping water.", "What is overfitting?", "Learning the training data so closely that the model does badly on new data."),
    ("🐬", "Dolphin", "Dolphins can sleep with one half of the brain at a time.", "Why keep a separate test set?", "To estimate how the model performs on data it never saw."),
    ("🦈", "Shark", "Sharks can sense the weak electric fields of other animals.", "Precision or recall: which counts the positives you missed?", "Recall. Missed positives lower it."),
    ("🐋", "Blue whale", "The blue whale is the largest animal known to have lived.", "What is an embedding?", "A vector of numbers where similar meanings sit close together."),
    ("🦐", "Mantis shrimp", "Mantis shrimp have far more kinds of colour receptors than we do.", "What does a convolution layer look for?", "Local patterns, such as edges, anywhere in the image."),
    ("🦑", "Squid", "Some squid have nerve fibres thick enough to see by eye.", "In RAG, what gets retrieved?", "Relevant chunks of documents, which are given to the language model."),
    ("🦀", "Crab", "Most crabs walk sideways.", "In reinforcement learning, what is epsilon-greedy?", "Usually take the best known action, sometimes a random one to explore."),
]

def banner(template, hour):
    _, greeting, top, middle, orb, y = [s for s in SKIES if s[0] <= hour][-1]
    art = template.replace('stop-color="#071a33"', f'stop-color="{top}"').replace('stop-color="#050b1d"', f'stop-color="{middle}"')
    extra = (f'<circle cx="1110" cy="{y}" r="30" fill="{orb}" opacity=".9"><animate attributeName="r" values="28;33;28" dur="4s" repeatCount="indefinite"/></circle>'
             f'<text x="44" y="46" style="text-anchor:start" font-size="18" letter-spacing="4" fill="{orb}">{greeting}</text>')
    return art.replace("</svg>", extra + "</svg>")

def creature_svg(emoji, name, fact):
    bubbles = "".join(f'<circle class="b" cx="{60 + i * 47 % 150}" cy="220" r="{2 + i % 4}" fill="none" stroke="#8ff6ff" style="animation-delay:-{i}s"/>' for i in range(6))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 210" role="img" aria-label="Creature of the day: {name}. {fact}">
<style>text{{font-family:'Segoe UI',system-ui,sans-serif}}.f{{animation:f 3.5s ease-in-out infinite alternate}}@keyframes f{{from{{transform:translate(0,8px) rotate(-5deg)}}to{{transform:translate(14px,-10px) rotate(5deg)}}}}
.g{{animation:g 2.5s ease-in-out infinite}}@keyframes g{{50%{{opacity:.35;r:80px}}}}.b{{animation:u 5s linear infinite;opacity:0}}@keyframes u{{15%{{opacity:.8}}100%{{transform:translateY(-220px);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect width="1200" height="210" rx="18" fill="#030612"/>
<circle class="g" cx="135" cy="105" r="68" fill="#8a2bff" opacity=".2"/>
<g class="f" style="transform-origin:135px 105px"><text x="135" y="138" font-size="92" text-anchor="middle">{emoji}</text></g>{bubbles}
<text x="270" y="62" font-size="18" letter-spacing="4" fill="#00f0ff">CREATURE OF THE DAY</text>
<text x="270" y="118" font-size="44" font-weight="800" fill="#ff2bd6">{name}</text>
<text x="270" y="166" font-size="23" fill="#e8fbff">{fact}</text></svg>'''

def today_block(now):
    _, _, _, question, answer = CREATURES[now.toordinal() % len(CREATURES)]
    return (f"<!--TODAY:START-->\n**🧠 Today's dive challenge:** {question}\n\n"
            f"<details><summary>Surface the answer</summary>\n<br>\n\n{answer}\n\n</details>\n<!--TODAY:END-->")

def run(now):
    emoji, name, fact, _, _ = CREATURES[now.toordinal() % len(CREATURES)]
    write = lambda path, text: (ROOT / path).write_text(text, encoding="utf-8", newline="\n")
    write("assets/banner.svg", banner((ROOT / "assets/banner-base.svg").read_text(encoding="utf-8"), now.hour))
    write("assets/creature.svg", creature_svg(emoji, name, fact))
    readme, count = re.subn(r"<!--TODAY:START-->.*?<!--TODAY:END-->", lambda _: today_block(now), (ROOT / "README.md").read_text(encoding="utf-8"), flags=re.S)
    assert count == 1, "README must hold exactly one TODAY block"
    write("README.md", readme)

if __name__ == "__main__":
    run(dt.datetime.now(IST))
