# Preview — one placeholder per destination (295)

Static preview built from the 245 reading shell and the real placeholder markup. Open `index.html` over `file://`; no network, no build.

## States

| Control | What it shows |
| --- | --- |
| `Chapter · sidebar` | Chapter placeholder seeded “Kejadian 2” (same anatomy as refresh). |
| `Chapter · refresh` | After: seeded “Kejadian 2”. Now: generic bible skeleton with no seed. |
| `Song · sidebar` | Song placeholder seeded “Jahowa Sihol Pujionku” / “HAL 1”. |
| `Song · search` | After: song placeholder seeded with the song title. Now: generic bible skeleton (the current bug). |
| `Service · sidebar` | Service placeholder seeded “Persembahan” / “Tata Ibadah”. |
| `Service · search` | After: tatib placeholder seeded with the service name. Now: generic bible skeleton. |
| `Search · click` | Search-results anatomy with “Yoh 3:16”, passage/song groups. |
| `Search · refresh` | After: same search-results anatomy/query. Now: generic bible skeleton. |
| `Media · rail` | Media Library rail placeholder: header, filters, count, three file-row skeletons. |
| `Media · direct` | After: the same three file-row skeletons. Now: the current empty spinner + “Loading files on this computer…”. |
| `After` / `Now` | Global mode: `After` is the intended fixed state; `Now` is the current buggy state for comparison. |
| Fetch | `Instant`, `Slow 1.2s`, `Very slow 2.5s` delay the arrival; the pending state is visible in the slow cases. |

The preview is design chrome, not the app: the stage is the 245 reduced shell. It shows the placeholder anatomy, seed, kind, bar, lock and busy state; the fetch behaviour itself is verified by probes/E2E after gate 1.

## Probe

```
python probe.py
```

The probe clicks each case in both modes and asserts the expected kind/seed/anatomy, printing a table. Exit 0 when all assertions pass.