# © 2026–2027 刘杨 Yang Liu · github.com/sgyliu8 · All rights reserved, terms: https://github.com/sgyliu8/sgyliu8/blob/main/LICENSE.md
"""Write the date of the newest change to any of the projects into both READMEs.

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
PROJECTS = ["sgyliu8.github.io", "sgyliu8/docs", "Hyper", "LeRobot"]      # with a folder when only that counts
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
    day = datetime.strptime(max(dates), "%Y-%m-%d")
    return f"<sub>最近更新：{day.year} 年 {day.month} 月 {day.day} 日。</sub>" if lang == "zh" else f"<sub>Last updated {day.day} {day:%B %Y}.</sub>"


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
    update([date for project in PROJECTS if (date := newest(fetch(project)))])
