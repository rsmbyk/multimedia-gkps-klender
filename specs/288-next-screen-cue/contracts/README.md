# Contracts: next-screen congregation cue

**Slice**: `specs/288-next-screen-cue` · **Card**: ITEM-311

**None.** The slice adds no HTTP route, view, model, serializer, API payload key, external service, third-party SDK or file/asset contract.

The projector page's existing internals are the only affected surface: `projector_controls.html` gains a non-interactive span and symbol, `static/web/projector.js` gains a local computation and toggle, and `static/styles/design/projector.css` gains one positioned rule. All are internal to the projector page; no other page consumes them, and no other consumer's contract changes.