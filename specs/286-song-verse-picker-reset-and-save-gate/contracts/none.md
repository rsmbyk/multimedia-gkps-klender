# Contracts: none

This slice exposes no external interface: no HTTP endpoint, no model, no migration, no companion
route and no event payload changes. The verse endpoint already returns `{id, number}`, and the
form already submits the hidden `name="verses"` IDs. The keep/filter and the gate re-run are
client-side internals of `static/web/entries.js`; the spec 210 picker contract and the spec 235
empty-song contract are unchanged.