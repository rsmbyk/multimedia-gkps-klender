# Contract: entry modal form fragment

Internal endpoint contract for the two fragment paths the slice touches. No route is added.

## `GET /editor/entry/new/`

Existing parameters: `kind`, `tatib`, `after`, `parent`. The slice adds one:

| Parameter | Required | Contract |
| --- | --- | --- |
| `slot` | no | Primary key of a FILL_IN row on `tatib`. Ignored for any other row, kind, an Edit form (`pk` in the path) or an Add-option form (`parent` present) |

When the slot resolves and `kind` is `text` or `media`, the response's `#id_title` input:

- has `value` equal to `slot.title` (an empty title yields an empty value);
- has the `readonly` attribute, no `disabled` attribute, and remains focusable;
- is the same input the form posts, so its value travels with the submit.

For every other case the input keeps its prior behaviour: value from the form, no `readonly`.

Real request from the live preview:

```
GET /editor/entry/new/?kind=text&tatib=324&slot=1948
→ 200, #id_title.value = "Doa Pembuka", readOnly = true
```

## `POST /editor/entry/validate/?entry=<slot pk>`

Unchanged in shape: the form posts its fields and the endpoint returns either JSON with the settled
value or a 400 HTML fragment. The slice changes only the 400 fragment: when `entry` resolves to a
fill-in on the slot's Tata Ibadah and the kind is `text` or `media`, `#id_title` carries the slot's
title and `readonly`, including when the posted `title` differs.

Measured on the two live servers with `title=HACKED` and no media file:

| Side | Status | `#id_title.value` | `readOnly` |
| --- | --- | --- | --- |
| base `335e82dd` | 400 | `HACKED` | `false` |
| slice worktree | 400 | `Liturgi` | `true` |

No new field is accepted, no new response code is introduced, and the JSON success shape is unchanged.
