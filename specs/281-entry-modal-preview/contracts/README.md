# Contracts: Preview the current value in a service entry's new/edit modal

**Spec**: `specs/281-entry-modal-preview/spec.md`

This slice exposes one interface: the read-only `POST /editor/entry/preview/` endpoint, documented
in full in `entry-preview.md` (JSON request, HTML fragment response, 400 cases, and what is
deliberately not exposed).

Nothing else is exposed: no save route, model endpoint, payload key or media HTTP contract is new.
Media markup is built client-side from the form's blob URL or sha256 and rendered by the dialog's
existing media renderers; an unsaved slides file is imported through the existing `/media/import`
helper before the fragment is built.