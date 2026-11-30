# Preview: Hide pending sidebar controls

**Spec**: `specs/262-pending-row-date-overlap/spec.md`
**Shape**: `live`
**Open**: `http://127.0.0.1:8792/` — home, then click through the rail; no deep link needed

## Run

```sh
MODE=serve WT="$WT" PORT=8792 PYTHON="$REPO/.venv/bin/python" COMPOSE="$REPO/docker-compose.yml" \
  bash ~/.hermes/skills/software-development/django-compose-test-loop/scripts/worktree.sh
```

The server is already running for gate 1; `$WT` is the slice worktree and `$REPO` the main checkout.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| Rest | open home → Tata Ibadah rail | date and Today badge painted; edit/delete hidden at `opacity 0` |
| Hover | rest on the row | edit/delete at `opacity 1`; marks step aside as before |
| Loading | click a dated service row, move the pointer off | controls stay at `opacity 0` with `pointer-events: none`; date, Today badge and name still painted |
| Loading, pointer on the row | click and keep the pointer there | same: the lock, not hover, decides |
| Loading, other sidebars | Kidung rail → non-hymn songbook → song row | controls gone; book code/name and song number/title stay painted |
| Settled | wait for the response | row dim and bars clear; hover/focus reveals controls again |
| Cancelled | click a second row mid-fetch | first row unlocks immediately and hover returns |
| Error | hold then fail the fetch | controls stay hidden until the full page load |

`preview-after.png` is the frozen gate-1 screenshot of the loading state; `probe.py` holds every
`window.fetch` response in-page for 2.5 s and reads the computed values.

## Live or static

**Live** — the change is a fetch-driven state, which a static page cannot show. It is served from
the slice worktree against the compose database, with the project's own templates, stylesheet and
script. No duplicate of the main checkout's port is involved.

## What is not a preview

A screenshot, a static image and a recording are not previews.
