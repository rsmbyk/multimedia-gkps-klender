# Data model: reading-stage edit history (in-memory only)

No server model, no storage. The whole model lives in `history.js` module
state for one document lifetime (research D6/D9). This file is the contract
the implementation and its tests share.

## History (stack)

- `key` — the page identity the stack belongs to: normalized `kind:id` from
  the live `#read` (`tatib`→`service`), e.g. `service:12`, `song:9`,
  `template:7`. Set by the first recorded entry; compared on every
  `shell:page` (D6).
- `entries` — ordered list, oldest first. Append-only except redo truncation.
- `pointer` — count of entries currently *applied*. `entries[pointer-1]` is
  the next undo; `entries[pointer]` is the next redo. `0 ≤ pointer ≤
  entries.length`.
- `idMap` — old pk → new pk resolutions minted by replayed creates/deletes
  (D2). Applied to every id a payload names at replay time (target id, seam
  markers `e<pk>`/`l<pk>`, parent markers, reorder payloads, verse orders).
  Cleared with the stack.

Invariant: at rest `entries.length === 0` (cluster hidden). A new recorded
save truncates `entries` to `pointer` before appending (FR-004).

## History entry

One per successful stage save (FR-002). Common fields:

| Field | Meaning |
| --- | --- |
| `op` | `create` \| `edit` \| `delete` \| `reorder` \| `screen-breaks` |
| `label` | verb phrase for aria/tooltip, e.g. `edit entry`, `add verse`, `reorder entries` |
| `targetKind` | `entry` \| `old-item` \| `verse` \| `screen-breaks` \| `record` (sidebar edit of the open record) |
| `targetId` | pk the undo/redo writes address (resolved through `idMap` at replay) |
| `saveUrl` | POST URL the original save used (edit/create distinguished by it), incl. `?tatib=` for creates |
| `getUrl` | edit-form GET URL for fresh guards (edit/delete/record ops) |
| `deleteUrl` | POST URL that deletes the target (create-undo, delete-redo) |
| `before` / `after` | field snapshots: ordered `[name, value]` pairs from `FormData` (values are strings; a `File` value is kept by reference, tab-lifetime only). `null` on the absent side of create/delete. Guard fields (`expected_version`, `expected_parent_version`) are **stripped at capture** and re-injected fresh at replay (D2). |
| `seam` | for `delete` (and choice-group creates): the insertion marker captured before deletion — `e<pk>`, `l<pk>`, or `start` — taken from the predecessor stage row. |
| `parentId` | for slot options / choice-group members: the parent entry pk as captured; resolved through `idMap` at replay. |

Op-specific payloads:

- `reorder` (entries): `beforeOrder` / `afterOrder` — full ordered pk lists
  of the service's entries (the `settled`/`sentOrder` pair, D1). Replay
  posts `{tatib, entries: [{entry: pk}, …]}`.
- `reorder` (verses): `beforeOrder` / `afterOrder` — ordered verse pk lists.
  Replay posts `{song, ordered_ids}`.
- `delete` (verse): `before` is `{lyric}` plus the captured full live order
  and the deleted verse's index (`verseIndex`, `verseOrder`); undo = create
  with `before.lyric`, then reorder with the new id spliced at `verseIndex`.
- `screen-breaks`: `before` / `after` are `{breaks, default_screen_mode}`;
  signatures are never captured (always read fresh, D2). `targetId` is the
  entry pk; `saveUrl` is its `screen-breaks` URL from the preview fragment.
- `delete` (choice group): `members` — ordered list of per-member
  `{fields, seam?, parentRef}` where the choice is first and each option's
  `parentRef` refers to the choice by its captured pk; undo replays creates
  in order, rewriting parent references through `idMap` (D4).
- `record` (sidebar edit of the open record): like `edit`, with `saveUrl` /
  `getUrl` from the generic editor routes; recorded only when the response
  kind/id matches the live page identity (D5).

## Cluster state (derived, never stored separately)

Rendered from `(entries, pointer, badgeVisible)` after every mutation:

- visible ⇔ `entries.length > 0` and the freshness badge is not showing.
- Undo enabled ⇔ `pointer > 0`; its label names `entries[pointer-1]`.
- Redo enabled ⇔ `pointer < entries.length`; its label names
  `entries[pointer]`.
- The morph-out-before-`hidden` sequencing and the 120ms fast path under the
  badge follow spec UI/UX; reduced motion collapses delays to 0.

## Lifecycle

`‖empty‖` —successful save→ `‖applied…‖` —undo→ pointer−1 —redo→ pointer+1
—new save→ truncate redo branch, append —identity change/`shell:page` with a
different key→ `‖empty‖` —tab close/reload→ module state gone (no code path).

No field is persisted, logged, or sent anywhere except back to the save
endpoints that produced it.
