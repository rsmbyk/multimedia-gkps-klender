# Contracts: Media Library row buttons hide again after the preview closes

**Spec**: [spec.md](../spec.md)

External contracts: **none**. No HTTP endpoint, payload, route, or stored
shape changes; the companion, Django views, and templates are untouched.

Internal DOM contract exercised by this slice (for orientation, not a
public interface):

- `preview.js` dialog `close` handler → restoration target resolution:
  `data-row-opener` trigger ⇒ enclosing `.media-library__file`; all other
  triggers ⇒ themselves, as today. Flavour unchanged: quiet
  (`gkpsFocus.restoreQuietly`) unless `keyboardOpened`, then a plain focus.
- Row paint rule → buttons paint on `:hover`, on
  `:focus:not(.focus-restore-quiet)` (the row), or on
  `:has(:focus:not(.focus-restore-quiet))` (a descendant), and outright
  under `@media (hover: none) and (pointer: coarse)`.
