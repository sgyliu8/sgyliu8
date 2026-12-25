"""Write the date of the newest change of each project into both READMEs.

Runs daily in GitHub Actions. Files change only when there is something new;
if GitHub cannot be read the script fails and leaves the files as they are.
"""
import json
import os
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWNER = "sgyliu8"
# Repository, with a folder when only that counts: its name in English and Chinese.
PROJECTS = {
    "sgyliu8.github.io": ("website", "网站"),
    "sgyliu8/docs": ("engine page", "发动机页面"),
    "Hyper": ("HyperLab", "HyperLab"),
    "LeRobot": ("SO101 learning lab", "SO101 学习实验台"),
}
START, END = "<!-- activity:start -->", "<!-- activity:end -->"


def fetch(project):
    repo, _, folder = project.partition("/")
    request = urllib.request.Request(f"https://api.github.com/repos/{OWNER}/{repo}/commits?per_page=20&path={folder}",
                                     headers={"Accept": "application/vnd.github+json"})
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def newest(commits):
    """Date of the first commit that is neither a merge nor made by a bot."""
    for item in commits:
        author = (item.get("author") or {}).get("login", "") + item["commit"]["author"]["name"]
        if not item["commit"]["message"].startswith("Merge ") and "[bot]" not in author:
            return item["commit"]["author"]["date"][:10]
    return None


def render(dates, lang):
    parts = []
    for project, date in sorted(dates.items(), key=lambda d: d[1], reverse=True):
        day, name = datetime.strptime(date, "%Y-%m-%d"), PROJECTS[project][lang == "zh"]
        parts.append(f"{name} {day.year} 年 {day.month} 月 {day.day} 日" if lang == "zh" else f"{name} {day.day} {day:%B %Y}")
    return "最近更新：" + "，".join(parts) + "。" if lang == "zh" else "Last updated: " + ", ".join(parts) + "."


def replace(text, body):
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("README needs exactly one pair of activity markers")
    head, rest = text.split(START)
    return f"{head}{START}\n{body}\n{END}{rest.split(END)[1]}"


def update(dates):
    for name, lang in (("README.md", "en"), ("README.zh.md", "zh")):
        path = ROOT / name
        old = path.read_text(encoding="utf-8")
        new = replace(old, render(dates, lang))
        if new != old:
            path.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    found = {project: newest(fetch(project)) for project in PROJECTS}
    update({project: date for project, date in found.items() if date})
