#!/usr/bin/env python3
"""Close the `board:item` anchors a merged PR references.

Run by .github/workflows/close-anchor-issues.yml on a merged pull request.
Only `Refs #N` in the PR's `## Refs` section is read; the PR must not use
`Closes`/`Fixes`/`Resolves`. The workflow closes on merge to `develop` or
`main` because those are the branches this repo merges PRs into.
"""

import json
import os
import re
import subprocess
import sys
import time


def fail(message):
    print(f"::error::{message}")
    raise SystemExit(1)


def gh(*args):
    return subprocess.run(["gh", *args], check=True, text=True, capture_output=True).stdout


def refs_section(body):
    match = re.search(r"^##\s+Refs\s*$(.*?)(?=^##\s+\S|\Z)", body, re.M | re.S)
    return match.group(1) if match else ""


def issue_numbers(text):
    return [int(n) for n in re.findall(r"#(\d+)", text)]


def main():
    dry_run = "--dry-run" in sys.argv
    body = os.environ.get("PR_BODY") or ""
    repo = os.environ.get("REPO") or "rsmbyk/multimedia-gkps-klender"
    pr_number = os.environ.get("PR_NUMBER") or "?"
    base_ref = os.environ.get("BASE_REF") or ""

    if base_ref not in ("develop", "main"):
        print(f"Skipping: PR merged to `{base_ref}`, not `develop` or `main`.")
        return
    if re.search(r"\b(Closes|Fixes|Resolves)\s*#(\d+)", body, re.I):
        fail("The PR uses a closing keyword; it must use `Refs #N` so the workflow closes the anchor.")

    numbers = issue_numbers(refs_section(body))
    if not numbers:
        print("No anchor issues referenced; nothing to close.")
        return

    raw = gh("issue", "list", "--repo", repo, "--state", "all", "--limit", "1000",
             "--json", "number,state,labels")
    anchors = {int(i["number"]): i for i in json.loads(raw)
               if any(label["name"] == "board:item" for label in i["labels"])}

    for number in numbers:
        issue = anchors.get(number)
        if issue is None:
            print(f"Skipping #{number}: not a `board:item` anchor.")
            continue
        if issue["state"] == "CLOSED":
            print(f"Skipping #{number}: already closed.")
            continue
        comment = f"Closed by PR #{pr_number} (merged to {base_ref})."
        if dry_run:
            print(f"WOULD CLOSE #{number} via PR #{pr_number} ({base_ref}).")
            continue
        gh("issue", "close", str(number), "--comment", comment)
        print(f"Closed #{number} via PR #{pr_number} ({base_ref}).")
        time.sleep(1)


if __name__ == "__main__":
    main()
