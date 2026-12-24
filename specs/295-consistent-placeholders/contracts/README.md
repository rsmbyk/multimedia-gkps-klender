# Contracts — spec 295

`none` — no endpoint, schema, template API or external interface changes.

The only new internal seam is a same-document resolution inside `navigate()`:
`(kind, source, url, current read) -> {kind, seed}`. It is not exported and not part of
any module contract; `seedFrom()`/`placeholderFor()` remain the existing internals.