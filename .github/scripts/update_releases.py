"""Fill the "Latest releases" section of README.md and releases.json from GitHub Releases.

releases.json is also read by williamjohanp.my.id, so keep its keys and fields stable.
A product shows up by itself once its repo has a published release.
"""
import json
import os
import re
import urllib.request
from datetime import datetime, timedelta, timezone

PRODUCTS = {
    "embun": ("Embun", "williamjohan/embun-releases"),
    "lacaknet": ("LacakNet", "williamjohan/lacaknet"),
    "bara": ("Bara", "williamjohan/karhutla-app"),
}
START, END = "<!-- releases:start -->", "<!-- releases:end -->"
WIB = timezone(timedelta(hours=7))


def latest(repo):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/releases?per_page=20",
        headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        releases = [r for r in json.load(response) if not r["draft"]]
    return max(releases, key=lambda r: r["published_at"], default=None)


def main():
    rows, data = [], {}
    for key, (name, repo) in PRODUCTS.items():
        release = latest(repo)
        if not release:
            print(f"{name}: no published release yet")
            continue
        date = datetime.fromisoformat(release["published_at"].replace("Z", "+00:00")).astimezone(WIB)
        version = re.sub(r"[^0-9A-Za-z.\-]", "", release["tag_name"]).lstrip("v")
        rows.append((date, f"- [**{name} v{version}**]({release['html_url']}), {date.day} {date:%b %Y}"))
        data[key] = {"version": version, "date": f"{date:%Y-%m-%d}", "url": release["html_url"]}
    if not rows:
        raise SystemExit("No releases found; files left unchanged.")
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
    with open("releases.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
        file.write("\n")


if __name__ == "__main__":
    main()
