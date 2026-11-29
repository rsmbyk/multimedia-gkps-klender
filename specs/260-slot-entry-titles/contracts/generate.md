# Contract: template generation

`POST /tatib/<template id>/generate/` — unchanged route, unchanged request shape. The request is one
JSON object with `name`, `date` and `slots[]`. A text/media slot sends:

```json
{"entry": 1948, "data": {"kind": "0", "title": "typed title", "text": "Doa dari slot."}}
```

A choice sends `{"entry": 1950, "option": 1951}`. The JSON field names, the two-step transaction,
the `Next`/`Create` guards and the refusal of an unsettled slot are unchanged.

## Title source (the only changed output)

| Resolved entry | Base title | Slice title |
| --- | --- | --- |
| TEXT from a fill-in | the settled form's `title` | the fill-in's `title` |
| MEDIA from a fill-in | the settled form's `title` | the fill-in's `title` |
| TEXT from a choice | the chosen option's `title` | the choice's `title` |
| MEDIA from a choice | the chosen option's `title` | the choice's `title` |
| SONG / SCRIPTURE from either | source title | source title (unchanged) |

Content is never rewritten: the text body, song verses, media identity, filename, order number and
screen mode all come from the same source as before. The template's own rows are not written.

`preview/check_generate.py` exercises this contract through the real endpoint on both worktrees;
its output is in the spec's `## UI/UX`.
