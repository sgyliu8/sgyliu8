"""Write the newest change of each public project into both READMEs.

The website shows only its date; its commit titles are not repeated here.

Runs daily in GitHub Actions. Files change only when there is something new;
if GitHub cannot be read the script fails and leaves the files as they are.
"""
import json
import os
import re
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWNER = "sgyliu8"
PROJECTS = {
    "sgyliu8.github.io": ("Website", "网站"),
    "Hyper": ("HyperLab", "HyperLab"),
    "LeRobot": ("SO101 lab", "SO101 实验室"),
}
DATE_ONLY = {"sgyliu8.github.io": ("https://sgyliu8.github.io/", "https://sgyliu8.github.io/zh/")}
START, END = "<!-- activity:start -->", "<!-- activity:end -->"


def fetch(repo):
    request = urllib.request.Request(f"https://api.github.com/repos/{OWNER}/{repo}/commits?per_page=20",
                                     headers={"Accept": "application/vnd.github+json"})
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def newest(commits):
    """First commit that is neither a merge nor made by a bot."""
    for item in commits:
        title = item["commit"]["message"].split("\n", 1)[0].strip()
        author = (item.get("author") or {}).get("login", "") + item["commit"]["author"]["name"]
        if title and not title.startswith("Merge ") and "[bot]" not in author:
            return {"title": title, "url": item["html_url"], "date": item["commit"]["author"]["date"][:10]}
    return None


def escape(text):
    text = re.sub(r"^\w+(\([^)]*\))?!?: ", "", text)      # "fix: ..." says nothing to a visitor
    text = text[:1].upper() + text[1:]
    text = text if len(text) <= 80 else text[:79].rstrip() + "…"
    text = re.sub(r"([\\`*_{}\[\]<>|#~])", r"\\\1", text)
    return text.replace("@", "@\u200b")     # never notify anyone


def render(rows, lang):
    lines = []
    for repo, row in sorted(rows.items(), key=lambda r: r[1]["date"], reverse=True):
        day = datetime.strptime(row["date"], "%Y-%m-%d")
        if lang == "zh":
            name, when = PROJECTS[repo][1], f"{day.year} 年 {day.month} 月 {day.day} 日"
            if repo in DATE_ONLY:
                lines.append(f"- [{name}]({DATE_ONLY[repo][1]})：{when}")
            else:
                lines.append(f"- {name}：[{escape(row['title'])}]({row['url']})，{when}")
        else:
            name, when = PROJECTS[repo][0], f"{day.day} {day:%B %Y}"
            if repo in DATE_ONLY:
                lines.append(f"- [{name}]({DATE_ONLY[repo][0]}): {when}")
            else:
                lines.append(f"- {name}: [{escape(row['title'])}]({row['url']}), {when}")
    return "\n".join(lines)


def replace(text, body):
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("README needs exactly one pair of activity markers")
    head, rest = text.split(START)
    return f"{head}{START}\n{body}\n{END}{rest.split(END)[1]}"


def update(rows):
    for name, lang in (("README.md", "en"), ("README.zh.md", "zh")):
        path = ROOT / name
        old = path.read_text(encoding="utf-8")
        new = replace(old, render(rows, lang))
        if new != old:
            path.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    found = {repo: newest(fetch(repo)) for repo in PROJECTS}
    update({repo: row for repo, row in found.items() if row})
