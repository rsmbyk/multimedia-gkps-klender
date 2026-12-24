---
id: ITEM-301
status: done
title: 'Show service media in the OBS media scenes'
type: feat
priority: P1
effort: L
created: 2026-12-11
updated: 2026-12-12
spec: ../specs/276-obs-media-source/spec.md
branch: feat/276-obs-media-source
pr: #717
issue: #716
closed_at: 2026-12-12
closed_reason: merged into develop (PR #717)
bump: minor
release_version: 1.52.0
---

# ITEM-301: Show service media in the OBS media scenes

## Summary

The livestream (OBS → YouTube) cannot show a service's media entries today: the
caption overlay deliberately paints nothing for them (`overlay/R6`), and the
Chrome projector that renders them serves only the room, on a different
computer with a different operator. This card adds a second, listen-only OBS
browser source that lives only in the media scenes (side-by-side and
corner-camera), follows the media entry the OBS dock last pointed at, holds
it — with its page or video position — across songs and text, and is prepared
in standby before the operator transitions to it. The existing dock gains, in
its transport row only, media controls: page strip, play/pause/stop, a fit
toggle and pan joystick for images and PDFs, and a confirmation guard before
any navigation away from a playing video. The room projector is unchanged.

## Notes

- Design settled with the owner in conversation, 2026-12-11; the full
  description is the spec draft `specs/276-obs-media-source/spec.md`
  (drafted in the plan folder during the design session; placement pending
  the move to the implementation agent).
- Families in scope: image, PDF, PPT/PPTX (slides), video. Audio-only
  entries are out of scope.
- Control lives in the existing OBS dock only — no second dock, no Chrome on
  the OBS computer. The dock's entry list and expanded entries gain nothing.
- No scene names are configured anywhere: the source belongs only in media
  scenes, so becoming active (Studio Mode preview or program) is itself the
  cue. Video restarts from the beginning on scene entry; resuming after an
  entry switch is always manual.
- Bytes stay local: the source fetches verified bytes from the on-machine
  companion by entry identity, and the dock reconciles missing bytes from
  the online store (the reading pages' manifest flow), so Saturday
  preparation and mid-service uploads from WhatsApp converge the same way.
- Two facts must be spiked before Plan can close (spec §Open questions): that
  OBS delivers `obsSceneChanged`/`obsSourceActiveChanged` to the page under
  the source's control level, and that it allows playback with sound without
  a user gesture; also that an HTTPS page in OBS's browser can fetch the
  loopback companion (Chrome already can).

## Acceptance sketch

- With a media entry pointed at in the dock, the media scene in OBS preview
  shows that image/page/clip before any transition; cutting to it on program
  reveals it instantly, with no loading state on air.
- Stepping the dock to a song pauses a playing video in place; stepping back
  shows the frozen frame and resumes only on the operator's play press.
- While a video plays, every navigation method (row click, arrows, strips,
  recenter, Go To, back to the service list) prompts before switching.
- A file uploaded mid-service (phone → companion-free upload) appears in the
  dock and on the source without refreshing any page.
- Image/PDF fit (contain/width/height) and joystick pan are remembered per
  entry; decks and video always contain-fit.

## Links

- Spec: `specs/276-obs-media-source/spec.md` (draft; see plan folder until placed)
- Related items: ITEM-272, ITEM-273, ITEM-274, ITEM-275 (live freshness /
  version-aware transitions this slice rides on)
