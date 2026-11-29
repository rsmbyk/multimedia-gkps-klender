## What

A service generated from a template names its new entries after the slot they replace. A text or
media entry created from a fill-in now carries that fill-in's title instead of the title typed into
the Set form, and one created from a choice carries the choice's title instead of the picked
option's. On the same path the text/media **Set** modal opens with that title prefilled and
non-editable — including after a validation-error re-render — while ordinary Add/Edit and a choice's
`+ Add option` keep their editable Title fields. Content, media identity and order are copied exactly
as before, and song/passage entries are untouched.

## Why

Owner report: `specs/260-slot-entry-titles/spec.md`; card `ITEM-280`.

## Evidence

- **Verification**: 11 test · 6 inspection · 1 manual
- **Convergence**: Converged in 2 passes · accepted gaps: none
- **Folded**: `docs/spec/reading.md` — `R36` modified (title source for generated entries; Set-field prefill and lock; ordinary modal paths unchanged) with three new scenarios
- **Board**: `ITEM-280` → In review, then Done before the merge
- **Version**: renumbered `1.37.16` → **1.37.17** in the pre-merge merge commit, because sibling 259 (PR #664) merged into `develop` with 1.37.16 first; `develop` is otherwise untouched by this slice
- **Refs** #662

Measured before/after, base `335e82dd` vs this branch:

| Case | Base | Branch |
| --- | --- | --- |
| Text fill-in Set Title `value` / `readOnly` | `""` / `false` | `Doa Pembuka` / `true` |
| Media fill-in Set Title | `""` / `false` | `Liturgi` / `true` |
| Keyboard `TYPED` into the locked field | accepted | value unchanged |
| Validation re-render (title posted as `HACKED`) | `HACKED` / `false` | `Liturgi` / `true` |
| Generated text fill-in / media fill-in / text choice / media choice | `HACKED` / `HACKED` / `Ops A` / `Gambar Opsi` | `Doa Pembuka` / `Liturgi` / `Penutup` / `Gambar Penutup` |

Seven new Django tests fail by name on unmodified `335e82dd` and all nine pass here;
`multimedia.web.test_tatib_templates` is 50/50 green on a throwaway database; the new E2E module
passes as a targeted run.

Push-step browser suite (the four affected modules, 70 tests): 4 errors — `test_a_fill_in_and_a_choice_settle_then_create`,
`test_copy_as_template_asks_and_copies`, `test_a_successful_create_clears_that_templates_progress` and
`test_the_mark_is_gone_after_create` — each reproduced with the same
`playwright._impl._errors.TimeoutError: Timeout 30000ms exceeded` on the detached base worktree
`335e82dd` with the same command and a throwaway database, so they are pre-existing navigation
timeouts on this loaded machine, not this slice. Three existing E2E helpers that typed into the
now-locked Title were updated to assert the prefill and `readOnly` instead (Convergence pass 1,
tasks T032/T033).

## Risk

Low. Only the title of a text/media entry created from a slot changes, and the Set modal's Title
field becomes read-only on that path — both are exactly what the report asked for. The template
itself is never written, validation and generation keep their single transaction, and no schema,
route or static asset changed. Reverting the one branch restores the old behaviour with no data
migration. One pre-existing red is unrelated: the board verifier's Backlog-order check reports
`ITEM-184` above `ITEM-156` on `develop` itself.
