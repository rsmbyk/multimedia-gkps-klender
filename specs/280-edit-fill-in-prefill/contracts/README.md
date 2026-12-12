# Contracts: Editing a settled fill-in reopens its form filled

**Spec**: `specs/280-edit-fill-in-prefill/spec.md`

## Interfaces exposed by this slice

| Interface | Kind | Defined in | Consumed by |
| --- | --- | --- | --- |
| `POST /editor/entry/new/` with `initial__<field>` pairs (existing route, existing fragment) | HTTP endpoint (additive parameters) | `slot-form.md` | `entries.js` (`openSlotForm` ← `generate.js`) |

## Not exposed

Nothing else. The validate endpoint, the generate/Create payload and every other route keep
their spec 167 shapes byte-for-byte; the only contract change is the additive, guarded
`initial__*` parameter set on the entry-form route defined in `slot-form.md`.
