# Requirements Checklist: Clean single-label TOTP provisioning URI without account suffix

**Spec**: `specs/300-totp-qr-label/spec.md` · **Created**: 2026-12-15 · **Depth**: Lite

- [x] CHK001 Is the default single-label URI format (`otpauth://totp/Multimedia%20GKPS%20Klender?secret=<canonical>&algorithm=SHA1&digits=6&period=30` with no `:settings` and no `&issuer=`) unambiguously specified? [Clarity, Spec §FR-001, §FR-002]
- [x] CHK002 Are all label combinations covered cleanly — default single label, explicit `issuer`+`account`, single-sided override, reserved-character escaping (`safe=''` for `:`/`/`/spaces), and both-empty `ValueError`? [Completeness, Spec §US2, §Edge Cases, §FR-002]
- [x] CHK003 Are `POST /settings/security/totp-qr/`, `manage.py generate_settings_totp`, and unchanged `app-settings/R2` guarantees (`192×192` SVG, modal `<dialog>`, manual setup key, headers, `--issuer`/`--label` flags) consistent across spec sections? [Consistency, Spec §FR-003]
- [x] CHK004 Are automated test criteria measurable for the default URI, all label overrides/rejections, and preserving full QR Versions 1–10 coverage (Version 7 default + Version 9 explicit-account)? [Measurability, Spec §FR-004, §SC-001, §SC-002]
- [x] CHK005 Does every user story scenario, edge case, and success criterion trace cleanly to `FR-001`–`FR-004` without coverage gaps? [Coverage, Spec §Requirements, §Success Criteria]
- [x] CHK006 Are `UI/UX: n/a`, the omitted-`&issuer=` duplication avoidance assumption, and unchanged RFC 6238 secret/code compatibility internally consistent? [Consistency, Spec §UI/UX, §Assumptions]
