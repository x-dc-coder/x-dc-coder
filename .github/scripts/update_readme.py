#!/usr/bin/env python3
"""Refresh the dynamic recently-updated section of the profile README."""
import json
import re
import subprocess
from datetime import datetime

README = "README.md"
START, END = "<!--START_SECTION:repos-->", "<!--END_SECTION:repos-->"
SKIP = {"x-dc-coder"}


def gh_api(*args):
    return subprocess.check_output(["gh", "api", *args], text=True)


def main() -> None:
    data = json.loads(
        gh_api(
            "users/x-dc-coder/repos?per_page=100&sort=pushed&direction=desc",
            "--jq",
            "[.[] | select(.fork == false and .archived == false) | {name, description, language, html_url, pushed_at}]",
        )
    )
    repos = [r for r in data if r["name"] not in SKIP][:5]

    lines = []
    for r in repos:
        desc = (r["description"] or "").strip()
        lang = r["language"] or ""
        when = datetime.fromisoformat(
            r["pushed_at"].replace("Z", "+00:00")
        ).strftime("%Y-%m-%d")
        bits = [f"[{r['name']}]({r['html_url']})"]
        if desc:
            bits.append(f"— {desc}")
        extras = [x for x in (lang, when) if x]
        if extras:
            bits.append(" · " + " · ".join(extras))
        lines.append("- " + "".join(bits))

    section = "\n".join(lines)

    with open(README, encoding="utf-8") as f:
        content = f.read()

    new_content = re.sub(
        rf"{START}.*?{END}",
        f"{START}\n{section}\n{END}",
        content,
        flags=re.S,
    )
    if new_content == content:
        print("No changes")
        return

    with open(README, "w", encoding="utf-8") as f:
        f.write(new_content)
    print("README updated")


if __name__ == "__main__":
    main()
