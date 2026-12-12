# Preview: replace the file on a media entry

**Spec**: `specs/271-replace-media-entry-file/spec.md`
**Shape**: `static`
**Open**: `specs/271-replace-media-entry-file/preview/preview.html` opened directly

## Run

```sh
# none: open the file directly in a browser
open specs/271-replace-media-entry-file/preview/preview.html
```

The page is a static assembly: the real media-entry classes and tokens, the editor dialog
geometry, and a simulated companion. It is opened over `file://`; no server of its own.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| default | open the page, click the row's Edit | File label, Upload tab, the current-file row inside the drop zone (success-green when available) above the prompt, title, fixed Save/Cancel |
| replaced | click a different library row | selected row, "This entry will use <name>. The current file stays in the library.", Save enabled |
| upload | choose Upload, choose/drop a file | selected-file area, "Already in Media Library" only when reused, Save enabled |
| missing current | close the dialog, turn on "Current file missing", reopen | danger row, Save disabled until a replacement is chosen, current row absent from the list |
| missing current + library unavailable | close, turn on both, reopen | current neutral strip (not red) with "Local library unavailable" |
| empty library | close, turn on "Empty library", reopen | "No media in this library yet" and the upload hint |
| library unavailable | close, turn on "Library unavailable", reopen | current neutral strip with "Local library unavailable" explanation, no file rows |
| dark | toggle "Dark theme" | tokens and selected states in the dark palette |
| short viewport | resize below ~700px height | scroll body moves, action row stays at the bottom |

## Live or static

**Static** is opened directly from the repository. It uses the project's real media-entry
classes, tokens and dialog measurements, but the library inventory, upload inspection and the
server save are simulated: a static page cannot show what fetches or what the API does.

## What is not a preview

A screenshot, a static image and a recording are not previews. The live check after implementation
opens the real `/tatib/<service>/` page, opens Edit media, replaces the file from the local Media
Library and by upload, and asserts the entry, the stage and the projector/dock follow the new file.
