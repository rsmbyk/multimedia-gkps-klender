# Data model: next-screen congregation cue

**Slice**: `specs/288-next-screen-cue` · **Card**: ITEM-311

**Persistent data: none.** No schema, model, migration, migration file, API payload key or stored state is added. The mark is a computed presentation state of the existing projector page.

## Runtime inputs (already present)

| Input | Shape | Use |
| --- | --- | --- |
| `screenData` | array of screens; each has `entry_index`, `blank`, `lines[]` (`voice`, `mark`, `text`) | `current + 1` is the immediate next screen |
| `entries` | map keyed by `entry_index`; text/song/moment entries | resolve the next screen's entry type (`text`) |
| `current` | current screen index | start of the lookup |

## Computed state

```
nextScreen = screenData[current + 1] || {}
nextEntry  = entries[nextScreen.entry_index]
nextHasCongregation =
  Boolean(nextScreen &&
    !nextScreen.blank &&
    nextEntry && nextEntry.type === 'text' &&
    (nextScreen.lines || []).some(line => line.voice === 'join' || line.voice === 'assembly'))
```

`nextHasCongregation` is the only new runtime value. It is not stored; `renderCue()` recomputes it each render and sets `cueCongregation.hidden = !nextHasCongregation`.

## DOM (no new component/API)

- `#cue-congregation` — `<span class="cue-congregation" id="cue-congregation" role="img" aria-label="Next screen has a line for the congregation" hidden>`; outside `#corner-cue`, sibling of `#keys` inside the projector's right-edge cluster.
- `#congregation-icon` — inline `<symbol>` (24×24 viewBox) inside the span; the span carries the 34×24 box/colour.
- `.cue-congregation` — CSS 34×24, `right: 74px; bottom: 20px`, `color: var(--on)`, `[hidden] { display: none }`.
- `#keys` — unchanged keyboard-shortcuts button; the mark is a sibling, not a child, so the button keeps its action and the mark is non-interactive.

## Edge behavior (pure inputs)

| Case | `nextHasCongregation` | Mark |
| --- | --- | --- |
| last screen (no `current + 1`) | false | hidden |
| next screen blank rest | false | hidden |
| next screen song/passage/media entry | false (not `text`) | hidden |
| next text screen leader/ordinary-only | false | hidden |
| next text screen any `join`/`assembly` line | true | shown |
| next screen is a new entry's first screen | true if that screen has a congregational line | shown |

## No schema/migration/payload

The change adds no database table, column, index, model field, serializer field, migration or request/response key. The projector page's JSON contract is unchanged.