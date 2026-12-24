# Contracts: none

This slice exposes no external interface: no HTTP endpoint, no model, no companion route and
no event payload changes. The preview payload a row builds client-side mirrors the existing
`reading/_preview_src.html` markup that `static/web/preview.js` already consumes for service
entries, and the keyboard/focus behaviour is internal to `static/web/media-library.js` plus
one stylesheet. The spec 276 stage-keyboard contract for this list (one stop per row's
actions group) is superseded for the Media Library file list only, by owner decision at
Clarify; stage-nav's behaviour everywhere else is untouched.
