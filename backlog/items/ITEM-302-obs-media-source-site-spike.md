---
id: ITEM-302
status: cancelled
title: 'Verify the OBS media source scene-entry restart on the projector computer'
type: chore
priority: P1
effort: S
created: 2026-12-12
updated: 2026-12-27
spec:
branch:
pr:
issue: 961
closed_at: 2026-12-25
closed_reason: Parked 2026-12-25 — needs the owner's OBS computer; non-blocking per spec 314 D010; FR-008 fallback pre-decided
bump:
release_version:
---

# ITEM-302: Verify the OBS media source scene-entry restart on the projector computer

## Summary

Spec 314's FR-008 (a held video restarts from the beginning when its scene
becomes active in preview or reaches program, pauses and rewinds when it
leaves) is built and covered in-browser, but its legs can only be verified
on the streaming computer's actual OBS build: event delivery under the
source's control level, event order in Studio Mode, unmuted programmatic
playback, and HTTPS→loopback companion fetch from OBS's browser. Research
(obs-browser source) says all four should hold by design; the spec carries
a pre-decided fallback (dock play press only) if any leg fails.

## Notes

- Spike steps: `specs/314-obs-media-source/quickstart.md` §OBS spike, then
  SC-001's manual pass (cue a video, preview the media scene, transition,
  confirm restart-from-beginning on both entries).
- If a leg fails, record which in the spec 314 closing report thread and
  apply the FR-008 fallback; no other requirement depends on the spike.
- Converge gap G1 of spec 314 (see its `converge.md`).
- Parked 2026-12-25 (cancelled): the spike needs the owner's OBS computer and
  cannot run from this checkout (spec 314 quickstart). It is non-blocking —
  spec 314 D010 records "None blocking Phase 1", and FR-008 is conditional
  with the dock play press (FR-009) as the pre-decided fallback. Run it
  on-site; record the outcome in `research.md` D010 and the spec 314 closing
  thread.

## Acceptance sketch

- On the projector computer: preview entry and program entry each restart
  the held clip from 0:00 with sound; leaving the scene pauses and rewinds;
  companion fetch from the production origin returns 200.

## Links

- Spec: `../specs/314-obs-media-source/spec.md` (spike steps in its
  `quickstart.md`)
- Related items: ITEM-342
