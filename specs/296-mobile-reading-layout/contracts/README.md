# Contracts: mobile reading layout revamp (296)

**Spec**: `specs/296-mobile-reading-layout/spec.md`

none — this slice exposes no external interface. No endpoint, payload, schema, URL, or saved-value contract changes (FR-018).

Internal behaviour contracts the implementation must preserve (not external interfaces):

- Row gesture outcomes dispatch the *existing* handlers (`data-editor-open`, `data-editor-delete`, `data-entry-edit`, `data-entry-delete`, `data-preview-open`, media handoff share/remove) with the same ids/payloads as today's buttons.
- The ＋ seam sheet opens the same entry forms with the same insertion markers (`data-entry-after`, start) as today's seam bars.
- Picker sheets commit to the same hidden selects/inputs and run the same cascades (book → chapter → verses; song → verses) as today's menus.
- The date modal commits to the same hidden date input the docked calendar writes today; only the commit moment moves (OK instead of day-tap at ≤720px).
- Gap confirm runs today's screen-break save payload unchanged.
