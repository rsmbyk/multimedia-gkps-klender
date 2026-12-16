#!/usr/bin/env python3
"""Require a PR to reference its anchor issues and cards, in both directions.

The PR template's `## Refs` section is the contract:

    ## Refs

    - Issues: #412
    - Cards: ITEM-301

Every card listed must have an anchor issue, and that issue must be listed.
Every issue listed must be a `board:item` anchor for a card listed. PRs use
`Refs`, never `Closes`/`Fixes`/`Resolves`; the close-on-merge workflow does
the closing.
"""

import json
import os
import pathlib
import re
import subprocess
import sys


def fail(message):
    print(f"::error::{message}")
    raise SystemExit(1)


def info(message):
    print(message)


def gh(*args):
    return subprocess.run(["gh", *args], check=True, text=True, capture_output=True).stdout


def frontmatter(path):
    text = path.read_text(errors="replace")
    match = re.match(r"---\n(.*?)\n---", text, re.S)
    if not match:
        return {}
    fields = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


def refs_section(body):
    match = re.search(r"^##\s+Refs\s*$(.*?)(?=^##\s+\S|\Z)", body, re.M | re.S)
    return match.group(1) if match else None


def issue_numbers(text):
    return [int(n) for n in re.findall(r"#(\d+)", text)]


def field_numbers(text):
    return [int(n) for n in re.findall(r"\d+", text)]


def card_ids(text):
    return sorted(set(re.findall(r"ITEM-\d+", text)))


def main():
    body = os.environ.get("PR_BODY") or ""
    repo = os.environ.get("REPO") or "rsmbyk/multimedia-gkps-klender"

    if not re.search(r"^##\s+Refs\s*$", body, re.M):
        fail("Add a `## Refs` section with `Issues:` and `Cards:` lines (see .github/pull_request_template.md).")
    refs = refs_section(body)
    if refs is None:
        fail("The `## Refs` section is empty.")
    issues = issue_numbers(refs)
    cards = card_ids(refs)
    if not issues:
        fail("The `## Refs` section lists no issues (`Issues: #...`).")
    if not cards:
        fail("The `## Refs` section lists no cards (`Cards: ITEM-...`).")

    if re.search(r"\b(Closes|Fixes|Resolves)\s*#(\d+)", body, re.I):
        fail("PRs must use `Refs #N`, never `Closes`/`Fixes`/`Resolves #N`; the close-on-merge workflow closes the anchor.")

    raw = gh("issue", "list", "--repo", repo, "--state", "all", "--limit", "1000",
             "--json", "number,title,labels,body")
    issues_by_number = {int(i["number"]): i for i in json.loads(raw)}

    cards_by_id = {}
    for path in pathlib.Path("backlog/items").glob("ITEM-*.md"):
        fields = frontmatter(path)
        if "id" in fields:
            cards_by_id[fields["id"]] = (path, fields)

    for card_id in cards:
        if card_id not in cards_by_id:
            fail(f"Card {card_id} has no file in backlog/items/.")
        _, fields = cards_by_id[card_id]
        anchor_numbers = field_numbers(fields.get("issue", ""))
        if not anchor_numbers:
            fail(f"Card {card_id} has no anchor issue in its `issue:` field.")
        if anchor_numbers[0] not in issues:
            fail(f"Card {card_id} anchors #{anchor_numbers[0]}, which the PR does not reference under `Issues:`.")

    for number in issues:
        issue = issues_by_number.get(number)
        if issue is None:
            fail(f"#{number} does not exist.")
        if not any(label["name"] == "board:item" for label in issue["labels"]):
            fail(f"#{number} is not a `board:item` anchor.")
        match = re.match(r"(ITEM-\d+)", issue["title"])
        if not match:
            fail(f"#{number} is not titled with a card ID (`ITEM-... — ...`).")
        card_id = match.group(1)
        if card_id not in cards:
            fail(f"PR references #{number} ({card_id}) but does not list {card_id} under `Cards:`.")

    info(f"OK: {len(cards)} card(s), {len(issues)} anchor issue(s), referenced both ways.")


if __name__ == "__main__":
    main()
