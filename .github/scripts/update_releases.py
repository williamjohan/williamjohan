"""Fill the "Latest releases" section of README.md from GitHub Releases."""
import json
import os
import re
import urllib.request
from datetime import datetime, timedelta, timezone

PRODUCTS = {"Embun": "williamjohan/embun-releases", "LacakNet": "williamjohan/lacaknet"}
START, END = "<!-- releases:start -->", "<!-- releases:end -->"
WIB = timezone(timedelta(hours=7))


def latest(repo):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/releases?per_page=20",
        headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        releases = [r for r in json.load(response) if not r["draft"]]
    if not releases:
        raise SystemExit(f"No published release in {repo}; README left unchanged.")
    return max(releases, key=lambda r: r["published_at"])


def main():
    rows = []
    for name, repo in PRODUCTS.items():
        release = latest(repo)
        date = datetime.fromisoformat(release["published_at"].replace("Z", "+00:00")).astimezone(WIB)
        version = "v" + re.sub(r"[^0-9A-Za-z.\-]", "", release["tag_name"]).lstrip("v")
        rows.append((date, f"- [**{name} {version}**]({release['html_url']}), {date.day} {date:%b %Y}"))
    rows.sort(reverse=True)

    with open("README.md", encoding="utf-8") as file:
        readme = file.read()
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise SystemExit("Release markers are missing from README.md.")
    head, rest = readme.split(START)
    tail = rest.split(END)[1]
    lines = "\n".join(line for _, line in rows)
    with open("README.md", "w", encoding="utf-8") as file:
        file.write(f"{head}{START}\n{lines}\n{END}{tail}")


if __name__ == "__main__":
    main()
