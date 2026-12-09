#!/usr/bin/env python3
"""Fill the <!-- REPOS:START --> ... <!-- REPOS:END --> block of README.md with all public repos."""
import json, os, re, urllib.request, datetime

USER = os.environ.get("GH_USER", "amitkcodes")
SKIP = {USER.lower(), f"{USER.lower()}.github.io"}
EMOJI = {"Python": "🐍", "HTML": "🌐", "JavaScript": "🟨", "TypeScript": "🔷", "Shell": "🐚", "Jupyter Notebook": "📓",
         "CSS": "🎨", "Java": "☕", "Go": "🐹", "HCL": "🏗️", "Dockerfile": "🐳", None: "📁"}

req = urllib.request.Request(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed",
                             headers={"Accept": "application/vnd.github+json",
                                      **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {})})
repos = json.load(urllib.request.urlopen(req))
repos = [r for r in repos if not r["fork"] and not r["archived"] and r["name"].lower() not in SKIP]

def nice(name):
    return re.sub(r"[_\-]+", " ", name).strip()

rows = ["| | Repository | What it is | ⭐ | Updated |", "|---|---|---|:-:|---|"]
for r in repos:
    lang = r.get("language")
    desc = (r.get("description") or "—").replace("|", "/")
    live = f" · [live]({r['homepage']})" if r.get("homepage") else ""
    upd = datetime.datetime.strptime(r["pushed_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%b %Y")
    rows.append(f"| {EMOJI.get(lang, '📁')} | [**{nice(r['name'])}**]({r['html_url']}){live} | {desc} | {r['stargazers_count']} | {upd} |")
block = "\n".join(rows) + f"\n\n<sub>🔄 Auto-updated {datetime.date.today():%d %b %Y} · {len(repos)} repositories</sub>"

readme = open("README.md", encoding="utf-8").read()
new = re.sub(r"(<!-- REPOS:START -->)(.*?)(<!-- REPOS:END -->)", lambda m: f"{m.group(1)}\n{block}\n{m.group(3)}", readme, flags=re.S)
if new != readme:
    open("README.md", "w", encoding="utf-8").write(new)
    print(f"README updated with {len(repos)} repos")
else:
    print("no change")
