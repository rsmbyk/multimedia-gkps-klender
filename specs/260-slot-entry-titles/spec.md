# Feature Specification: Generated entries carry the slot's title

**Slice**: `specs/260-slot-entry-titles`
**Branch**: `feat/260-slot-entry-titles`
**Created**: 2026-11-29
**Status**: Accepted at gate 1, 2026-11-29.
**Capability read before writing**: `docs/spec/reading.md` (`R34`–`R38` cover templates and
generation; `R36` already states that a generated service copies the template's order with each slot
replaced in place and that **Set** opens that kind's New modal and only validates. No requirement
states whose title the replacement carries or what the Set modal's Title field holds, so this slice
**modifies `reading/R36`** rather than adding a parallel rule.)
**Input**: "when creating a fill-in/choices text/media entries from template, the created entries
should use the fill-in/choices' title (instead of the choice's title). also, pre-refill and prevent
edits on the title field in text and media entry modals when opening it via fill-in set button"
**Demand**: `ITEM-280` (reserved in `Speccing`, re-check before delivery)

## User Scenarios & Testing

### US1 — A generated entry names the slot it replaced (P1)

**Why this priority**: this is the reported defect. A fill-in settled through **Set** currently
carries whatever the operator typed into the modal's Title field into the generated service, and a
choice currently copies its picked option's title. The template's own title for the slot — the line
the operator read while filling the order — disappears from the finished Tata Ibadah.

**Independent Test**: generate a service from a template holding one text fill-in titled
`Doa Pembuka` and one text choice titled `Nyanyian Penutup`, settle them with a different form
title and an option titled differently, then read the generated rows' `title` fields through the
endpoint's response and the database.

**Acceptance scenarios**

1. **Given** a template text fill-in titled `Doa Pembuka` and a settled form whose Title reads
   `Something else`,
   **When** the service is created,
   **Then** the generated entry's title is `Doa Pembuka` and the template is unchanged.
2. **Given** a template text or media choice titled `Nyanyian Penutup` whose chosen option carries
   its own distinct title,
   **When** the service is created,
   **Then** the generated entry's title is `Nyanyian Penutup`, not the option's title, and the
   option's content (words or media identity) is the one copied.

### US2 — The Set modal starts with the slot's title and holds it (P2)

**Why this priority**: the operator should not have to retype the title, and should not be able to
give the same slot two different names across the two steps. This is the visible half of the report
and is reachable by hand from a template's **Use template** dialog.

**Independent Test**: open **Set** on a text fill-in and a media fill-in in a live template page,
read the Title input's value and `readOnly` property, try to type into it, then submit an invalid
form and read the re-rendered field again.

**Acceptance scenarios**

1. **Given** a text fill-in titled `Doa Pembuka` in the Use template dialog,
   **When** its **Set** button opens the text entry modal,
   **Then** the Title input's value is `Doa Pembuka` and the field is not editable.
2. **Given** the same modal,
   **When** a keyboard or paste tries to change the Title,
   **Then** the value remains `Doa Pembuka`.
3. **Given** a media fill-in titled `Liturgi`,
   **When** its **Set** button opens the media entry modal,
   **Then** its Title input is likewise prefilled and non-editable.
4. **Given** a Set form submitted with an invalid required field,
   **When** the validation error re-renders the form,
   **Then** the Title is still prefilled with the slot's title and still non-editable.

### US3 — Every other entry modal keeps its own title (P2)

**Why this priority**: the lock is bound to the fill-in Set path, not to the entry form in general.
Ordinary entries and a choice's options must stay editable, or the template becomes impossible to
author.

**Independent Test**: open `+ Text`, `+ Media`, a text row's Edit, and `+ Add option` from a choice
row on the same template page; each Title field is blank or holds its own entry's title and accepts
typing.

**Acceptance scenarios**

1. **Given** any ordinary Add or Edit entry modal,
   **When** it opens,
   **Then** no slot title is prefilled and the Title field accepts typing.
2. **Given** a choice row's **Add option**,
   **When** its entry modal opens,
   **Then** the option's Title field is empty and editable, and the saved option keeps its own title.

## Edge Cases

- A fill-in with an empty title: the modal's Title is empty and non-editable, and generation stores
  an empty title — no placeholder text is invented.
- A song or passage fill-in has no Title field in its modal and paints its stage label from the
  citation. The generation-time override is limited to text and media (assumption 8); song and
  passage entries keep their source's title exactly as before.
- A choice with no options cannot be settled; generation still refuses it, unchanged.
- The template is never written: validation and generation continue to create the service in one
  transaction and leave the template byte-identical.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | At generation, the entry replacing a fill-in SHALL carry that fill-in's title, whatever title the settled form data holds. | `reading/R36` |
| FR-002 | At generation, the entry replacing a choice SHALL carry that choice's title, not the chosen option's title, and SHALL otherwise keep the option's content. | `reading/R36` |
| FR-003 | Opening a text or media entry modal through a fill-in's **Set** button SHALL prefill the Title field with that fill-in's title and SHALL make the field non-editable. | `reading/R36` |
| FR-004 | The prefill and non-editable state SHALL survive a validation-error re-render of the Set form. | `reading/R36` |
| FR-005 | The ordinary Add/Edit entry modals and a choice's **Add option** SHALL keep the Title field empty or their own, editable, and SHALL NOT receive a slot prefill. | `reading/R36` |

### Key Entities

- **Slot** — a fill-in or choice on a template (`ServiceEntry.kind` 5 or 6), carrying its own title,
  its `fill_kind` and (for a choice) ordered option entries.
- **Generated entry** — the ordinary `ServiceEntry` created in the dated service at **Create** to
  replace a slot in the copied order.
- **Set form** — the fetched entry form whose action is rewritten to the validate endpoint while a
  fill-in is being settled; it writes nothing to the template.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A text fill-in's generated entry title equals the fill-in's title, not the settled form's title | Django test through `web-tatib-generate` |
| SC-002 | A choice's generated entry title equals the choice's title, not the option's title, for both text and media choices | Django test through `web-tatib-generate` |
| SC-003 | A Set form's Title input is prefilled and non-editable on first paint and after a validation error | Live browser probe of computed `value` / `readOnly` |
| SC-004 | Ordinary and Add option modals remain editable with no slot title | Live browser probe and the template test module |
| SC-005 | Existing template/generation behaviour (order, option content, template immutability, refusing unsettled slots) is unchanged | `multimedia.web.test_tatib_templates` |

## UI/UX

**Live preview**: `http://127.0.0.1:8780/tatib/324/` — served by the slice worktree with the change
applied in place; from `/`, click **Tata Ibadah**, then `Spec 260 — slot titles`, then **Use
template**, then a row's **Set**. The comparison surface is `http://127.0.0.1:8781/tatib/324/`
served by the detached base worktree at `335e82dd`; both use the same database and template.
`preview/probe.py` drives both, `preview/seed.py` builds the fixture and `preview/check_generate.py`
reads the generated rows through the real endpoint. Every state below is reachable by hand.

| Case (1440×900, Chromium, Title input) | Base = `335e82dd` | Slice worktree |
| --- | --- | --- |
| Text fill-in Set — `value` | `""` | `"Doa Pembuka"` |
| Text fill-in Set — `readOnly` / `disabled` | `false` / `false` | `true` / `false` |
| Text fill-in Set — value after keyboard `TYPED` | `"TYPED"` | `"Doa Pembuka"` |
| Media fill-in Set — `value` / `readOnly` | `""` / `false` | `"Liturgi"` / `true` |
| Validation re-render (400, POST title `HACKED`) — `value` / `readOnly` | `"HACKED"` / `false` | `"Liturgi"` / `true` |
| Ordinary `+ Text` / `+ Media` / choice `Add option` — `value` / `readOnly` | `""` / `false` | `""` / `false` |

| Generated row (template titles: `Doa Pembuka`, `Liturgi`, `Penutup`, `Gambar Penutup`; form title `HACKED`; option titles `Ops A`, `Gambar Opsi`) | Base | Slice |
| --- | --- | --- |
| Text from fill-in | `HACKED` | `Doa Pembuka` |
| Media from fill-in | `HACKED` | `Liturgi` |
| Text from choice | `Ops A` | `Penutup` |
| Media from choice | `Gambar Opsi` | `Gambar Penutup` |
| Entry content (text words, media identity, order) | unchanged | unchanged |

The only visible difference is the prefilled, locked Title; no frame geometry, colour or type changes.

## Assumptions

1. **Non-editable** is implemented as `readonly`, not `disabled`: the field stays focusable and
   copyable and still submits its value, while the server owns the authoritative title. No new
   script is needed for the lock.
2. A choice's option keeps its own title on the template; the new rule changes only the title of the
   entry created in the generated service.
3. Prefill/lock applies only when the modal is opened by a fill-in's **Set** button; `Add option`,
   ordinary Add and Edit are untouched (FR-005).
4. The change is a `patch` bump: a user-visible correction with no schema or route change.
5. The slice worktree is cut from `origin/develop` at `335e82dd` because the local `develop` checkout
   is behind its remote-tracking ref; that commit is the preview's comparison surface.
6. **Chronology**: the change is present uncommitted in the slice worktree and is the live preview;
   the spec pack is written from the measured behaviour so its `UI/UX` values are observed ones. No
   commit precedes Fold.
7. Card `ITEM-280` is reserved by the agent from the owner's report and sits in `Speccing`; only the
   owner promotes it to `Ready` at gate 1.
8. The generation-time override covers text and media only. The one Clarify marker was asked through
   the native question tool and timed out with no answer; the recommended choice — matching the
   report's own wording — is recorded here instead of being inferred from silence, and the owner may
   reopen it.

## Clarifications

Zero `[NEEDS CLARIFICATION]` markers remain. The single marker (song/passage scope) was presented
once through the native question UI, timed out unanswered, and was closed with the recommendation
recorded as assumption 8. Nothing was deferred: if the owner wants all four fill kinds covered,
that is a spec change and re-enters at Specify.
