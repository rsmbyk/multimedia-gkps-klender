# Quickstart: Editing a settled fill-in reopens its form filled

**Spec**: `specs/280-edit-fill-in-prefill/spec.md`

## Prerequisites

- The repo venv (`/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python`) with Django
  and Playwright's Chromium installed for the e2e.
- `DJANGO_DEVELOPMENT_MODE=True` selects the throwaway SQLite database; tests use the Django
  test database (`--keepdb` for repeat runs). No companion is needed: the media e2e mocks it at
  the loopback boundary, doubles only at that process boundary (TDD-03).

## Setup

None beyond the prerequisites. For the live preview instead, follow
`specs/280-edit-fill-in-prefill/preview/README.md` (migrate + seed + runserver).

## Run

```sh
# Server-side bound-rendering tests (the six SlotEndpointTests additions)
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  multimedia.web.test_tatib_templates.SlotEndpointTests.test_editing_a_settled_text_fill_in_opens_with_its_text_and_mode \
  multimedia.web.test_tatib_templates.SlotEndpointTests.test_editing_a_settled_song_fill_in_opens_with_song_and_verses \
  multimedia.web.test_tatib_templates.SlotEndpointTests.test_editing_a_settled_scripture_fill_in_opens_with_its_passage \
  multimedia.web.test_tatib_templates.SlotEndpointTests.test_editing_a_settled_scripture_fill_in_keeps_its_edition \
  multimedia.web.test_tatib_templates.SlotEndpointTests.test_editing_a_settled_media_fill_in_opens_with_its_file \
  multimedia.web.test_tatib_templates.SlotEndpointTests.test_settled_values_only_prefill_their_own_fill_in \
  tests.test_tatib_generate_contract --keepdb

# Browser acceptance: settling then Edit, per kind, plus restored drafts
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  tests.e2e.test_generate_fill_in_edit_prefill --keepdb

# Neighbours that must stay green
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_edit_revises_a_settled_fill_in \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_a_fill_in_and_a_choice_settle_then_create \
  tests.e2e.test_use_template_progress --keepdb
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Bound rendering per kind + cross-template guard | server tests above | `OK` (6 new + 3 contract tests) |
| Edit reopens filled, per kind, in a real browser | e2e above | `OK` (4 tests) |
| Neighbouring generate/progress behaviour unchanged | neighbours above | `OK` |
| Red before green (base comparison) | this slice's two test files copied into a detached worktree at the base commit `32bd7909`, same commands | the 4 bound-rendering tests and the e2e fills FAIL on blank forms (the guard test passes both sides by design) |

## Not yet runnable

- Nothing. The media fill's companion is mocked in the e2e; against a real companion the same
  test's route mock is the only difference.
