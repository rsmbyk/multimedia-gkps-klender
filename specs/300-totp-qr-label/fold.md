# Fold: Clean single-label TOTP provisioning URI without account suffix

**Capability**: `docs/spec/app-settings.md`
**Folded at**: 2026-12-16

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `modified` | `R2` | Specified the suffix-free default canonical `otpauth://` URI (`otpauth://totp/Multimedia%20GKPS%20Klender?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30`, omitting `:account` and `&issuer=` unless an explicit non-empty account suffix is supplied, percent-encoding with `safe=''`, failing closed with `ValueError` on blank labels, and preserving `--issuer`/`--label` overrides on `manage.py generate_settings_totp`), and updated the QR decode scenario to assert no `:settings` or `&issuer=` (requirements count `5 → 5`). |

## Drift guard

- **Files changed in this capability**: `multimedia/app_settings/totp.py`, `multimedia/app_settings/management/commands/generate_settings_totp.py`, `multimedia/app_settings/tests.py`
- **Declared no behaviour change**: no — removes the default `settings` account suffix and redundant `&issuer=` query parameter under `app-settings/R2` so authenticator apps display strictly `Multimedia GKPS Klender`.
