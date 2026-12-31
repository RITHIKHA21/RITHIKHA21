"""Rewrite the README's dive log with the latest commit of my recently pushed repositories."""
import html, json, os, re, urllib.request

USER = "RITHIKHA21"

def get(path):
    headers = {"User-Agent": "dive-log", "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com" + path, headers=headers), timeout=30) as r:
        return json.load(r)

def line(repo, commit):
    message = commit["commit"]["message"].splitlines()[0][:80]
    message = re.sub(r"([\\`*_\[\]|@#])", r"\\\1", html.escape(message))  # no markup or mentions from commit text
    return f"- `{commit['commit']['author']['date'][:10]}` **[{repo['name']}]({repo['html_url']})** · {message}"

def update(readme, lines):
    block = "<!--LOG:START-->\n" + "\n".join(lines) + "\n<!--LOG:END-->"
    new, count = re.subn(r"<!--LOG:START-->.*?<!--LOG:END-->", lambda _: block, readme, flags=re.S)
    assert count == 1, "README must hold exactly one LOG block"
    return new

if __name__ == "__main__":
    repos = [r for r in get(f"/users/{USER}/repos?sort=pushed&per_page=30") if not r["fork"] and r["name"] not in (USER, "sample", "myrepo")]
    lines = [line(r, get(f"/repos/{USER}/{r['name']}/commits?per_page=1")[0]) for r in repos[:4]]
    assert lines, "nothing to log, leaving the README as it is"
    with open("README.md", encoding="utf-8") as f:
        text = update(f.read(), lines)
    with open("README.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
