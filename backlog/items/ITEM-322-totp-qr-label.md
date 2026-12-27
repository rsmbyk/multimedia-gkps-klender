---
id: ITEM-322
status: done
title: 'Remove settings suffix from TOTP authenticator label'
type: fix
priority: P2
effort: S
created: 2026-12-15
updated: 2026-12-16
spec: specs/300-totp-qr-label
branch: fix/300-totp-qr-label
pr: 758
issue: 757
closed_at: 2026-12-16
closed_reason: merged into develop via #758
bump: patch
release_version: 1.52.0
---

# ITEM-322: Remove settings suffix from TOTP authenticator label

## Summary

`DEFAULT_ACCOUNT = 'settings'` in `multimedia/app_settings/totp.py` causes `build_otpauth_uri()` to emit `otpauth://totp/Multimedia%20GKPS%20Klender:settings?...&issuer=Multimedia%20GKPS%20Klender`, which Google Authenticator displays with a `settings` suffix after `Multimedia GKPS Klender`. Remove the default account suffix and omit `&issuer=` when no account suffix is provided so authenticator apps display strictly `Multimedia GKPS Klender` without a suffix or duplicated name.

## Notes

- Owner report after scanning the fixed staging QR code (`spec 299`): Google Authenticator shows `settings` after `Multimedia GKPS Klender`, and the entry should display only `Multimedia GKPS Klender` without any suffix.
- Per Google Authenticator's Key URI Format, passing both a single label (`Multimedia%20GKPS%20Klender`) and `&issuer=Multimedia%20GKPS%20Klender` causes authenticator apps to duplicate the name (`Multimedia GKPS Klender (Multimedia GKPS Klender)` or `Multimedia GKPS Klender: Multimedia GKPS Klender`), and a trailing empty account (`Issuer:`) can be rejected. Omitting both `:account` and `&issuer=` when `account` is blank produces `otpauth://totp/Multimedia%20GKPS%20Klender?secret=<SECRET>&algorithm=SHA1&digits=6&period=30`, displaying strictly `Multimedia GKPS Klender`.
- Explicit non-empty `account` + `issuer` callers (including `manage.py generate_settings_totp --label <name>`) keep standard `Issuer:Account` + `&issuer=Issuer` output.
- As a side effect, the default 32-char secret URI shrinks from 160 bytes (QR Version 9, 53×53) to 116 bytes (QR Version 7, 45×45).

## Acceptance sketch

- Given `APP_SETTINGS_TOTP_SECRET` is configured, when `POST /settings/security/totp-qr/` or `manage.py generate_settings_totp` builds the default provisioning URI, then the URI is `otpauth://totp/Multimedia%20GKPS%20Klender?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30` (no `:settings`, no `&issuer=`) and decodes cleanly from the returned QR SVG.
- Given a caller supplies both a non-empty `issuer` and non-empty `account`, when `build_otpauth_uri()` runs, then it emits `otpauth://totp/<issuer>:<account>?secret=<CANONICAL>&issuer=<issuer>&algorithm=SHA1&digits=6&period=30`; given both `issuer` and `account` are empty/blank, it raises `ValueError`.

## Links

- Spec: [300](../../specs/300-totp-qr-label/spec.md)
- Related items: [ITEM-321](ITEM-321-totp-qr-format-bits.md), [ITEM-320](ITEM-320-app-settings.md)
