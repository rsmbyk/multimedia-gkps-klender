# Requirements Checklist: core public operational and discovery endpoints

**Spec**: `specs/297-core-public-endpoints/spec.md` · **Created**: 2026-12-15 · **Depth**: Lite

- [ ] CHK001 Are all six requested endpoints (`/healthz`, `/status`, `/robots.txt`, `/sitemap.xml`, `/favicon.ico`, `/.well-known/security.txt`) specified with status codes, `Content-Type`, `Cache-Control`, and response shapes? [Completeness, Spec §FR-001–FR-006]
- [ ] CHK002 Is `/healthz` explicitly separated from `/status` by requiring zero database queries and tolerating `MAINTENANCE_MODE=true` and Railway's `Host: healthcheck.railway.app`? [Clarity, Spec §US1, §FR-001]
- [ ] CHK003 Are the failure mode (`503`, `status: degraded`, `checks.database: error`) and non-leakage constraints of `/status` explicitly stated without ambiguity? [Clarity, Spec §US1, §FR-002]
- [ ] CHK004 Is the staging-safe default (`SITE_INDEXABLE=False`) reflected across both `/robots.txt` and `/sitemap.xml`, and does `/sitemap.xml` exclude `/tatib/` and soft-deleted songbooks/songs (including active songs inside soft-deleted books)? [Completeness, Spec §US2, §Edge Cases, §FR-003–FR-004]
- [ ] CHK005 Is the `/favicon.ico` requirement unambiguous that `static/assets/gkps.png` is served directly at `200 OK` (`image/png`) rather than redirected? [Clarity, Spec §US3, §FR-005]
- [ ] CHK006 Are the RFC 9116 fields for `/.well-known/security.txt` (`Contact` email + GitHub Security Advisories URL, `Preferred-Languages: id, en`, `Canonical`, `Expires`) completely specified? [Completeness, Spec §US4, §FR-006]
- [ ] CHK007 Are HTTP method rules (`GET` and `HEAD` allowed, `405` on others) and reverse-proxy HTTPS origin handling (`SECURE_PROXY_SSL_HEADER`) consistent across all endpoints that emit URLs? [Consistency, Spec §Edge Cases, §FR-007]
- [ ] CHK008 Are existing `routing/R1`–`R4` routes, custom error handlers, and `/` maintenance gating explicitly preserved unchanged? [Consistency, Spec §Edge Cases, §FR-008]
- [ ] CHK009 Are all defaults taken when the request was silent (indexing default, version authority, caching, methods) explicitly documented in Assumptions alongside the Clarify rulings? [Completeness, Spec §Assumptions, §Clarifications]
- [ ] CHK010 Is every functional requirement (`FR-001`–`FR-008`) traceable to acceptance scenarios and measurable success criteria (`SC-001`–`SC-007`)? [Coverage, Spec §Requirements, §Success Criteria]
- [ ] CHK011 Is the revised `/favicon.ico` requirement unambiguous that a committed multi-size `static/assets/favicon.ico` (16×16, 32×32, 48×48 derived from `gkps.png`) is served directly at `200 OK` (`image/x-icon`) rather than raw `gkps.png` or a redirect (superseding CHK005)? [Clarity, Spec §US3, §FR-005]
