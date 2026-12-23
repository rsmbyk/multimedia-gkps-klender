# Contracts: Escape or right-click cancels a reorder drag

**Spec**: `specs/308-drag-cancel-escape-right-button/spec.md`

none — no external interface is exposed or changed. The reorder endpoints
(`/editor/entry/reorder/`, `/editor/verse/reorder/`) keep their payloads, and a
cancelled drag posts nothing to them (FR-001–FR-005).
