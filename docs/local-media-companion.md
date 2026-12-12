# Local Media Library companion

The companion runs in the project's Docker Compose stack and stores media bytes
and its SQLite index in a Docker-managed named volume. It serves both the local
Chrome browser and OBS's browser dock through host loopback, so no Python
process needs to be started separately and no host folder needs to be chosen.

## First-time setup on a projector computer

1. Install Docker Desktop (Windows or macOS) or Docker Engine with the Compose
   plugin (Linux), and configure Docker to start when you log in.
2. Get the project checkout on that computer and start the stack from the
   project root with the launcher, which also mounts this computer's fonts:

   ```sh
   docker\up.ps1 --build     # Windows PowerShell
   ./docker/up.sh --build    # macOS and Linux
   ```

   Plain `docker compose up --build -d` still works: it starts the same stack
   without the computer's font directories. No `.env` is needed; copy
   `.env.example` to `.env` only to override the ports or other defaults.

3. Open the companion's configuration page at `http://127.0.0.1:63174/` and
   record the origins this computer accepts — the production site's origin
   first (scheme and hostname, with a nonstandard port only if the site uses
   one), then any other environment you project from, such as staging. The
   local origins at the effective `WEB_PORT` (`63404` by default) are always
   allowed and are shown read-only.

Once the stack is running, the production site and local web app can use the
Media Library. The browser reaches the helper at `http://127.0.0.1:63174`.
Compose binds that port to host loopback only; do not expose it through a proxy
or a public network interface. The companion checks the request host and the
exact browser origin against the recorded origins on every request, plus a
session token for writes from the recorded origins. A request from an origin
that is not recorded is refused with a message naming this page. A browser may
ask for permission to access a local network service; allow it for the
configured app origin.

## Starting it later

If the stack is running, the companion is already available. When Docker starts
after login, Compose's `unless-stopped` restart policy brings the companion
back automatically, provided it was not explicitly stopped. If the containers
were removed with `docker compose down`, run `docker compose up -d` again. To
rebuild after updating the project, use `docker compose up --build -d`.

## Storage and removal

Compose creates a named volume called `<compose-project>_media_library_data`.
It keeps the file bytes and `index.sqlite3` together across container restarts,
image rebuilds, and ordinary `docker compose down` / `docker compose up` cycles.
Operators manage files through the Media Library page; they do not need to
browse the volume or know its path. The status popup shows connection, file
count, and total size when connected, without disclosing a folder location.

Removing only the companion volume permanently deletes that computer's local
Media Library, including its recorded origins. `docker compose down -v` removes
all volumes for this Compose project, including both the media library and the
local PostgreSQL database. Do not use it as a routine restart command. Cloud sync, volume migration, and
backup/restore controls are not part of this version.

## Availability and file behavior

If the companion is stopped or the browser cannot connect to it, the status
shows `Connection — Unavailable`; counts and size are hidden. Service entries
remain saved and show `Local library unavailable` because file availability
cannot be checked. When connected, the app verifies each file against its
SHA-256 identity. The companion checks content signatures, enforces the 200 MB
limit, stores files by fingerprint, and keeps the first library filename for
identical bytes. Removing a file from this computer does not delete the service
entry. Unused-file cleanup runs only after a complete server reference
inventory is received.

The first version stores images, audio, video, PDF, PPT, and PPTX files. It does
not render file contents in Preview, the projector, or OBS.

## Uploading without the companion

If the companion cannot be reached from the browser — not running, not
installed on this computer, or unreachable — the media entry dialog's Upload
tab still works. The browser identifies the file itself (SHA-256 fingerprint
and content-signature family, the same checks the companion performs),
registers the identity with Django, uploads the bytes directly to the
temporary online store with a signed URL, and only then saves the entry. The
fallback engages on any companion failure during choosing or saving; a file
the companion *refuses* (unsupported or malformed) is still refused.

The entry's file then lives in the temporary store for seven days, like any
shared file. A companion-equipped computer (for example the projector
computer) acquires it by fingerprint on its next visit under the existing
rules; if no companion fetches it within seven days, the temporary copy
expires and the entry shows the usual missing-file state until the same
bytes are uploaded again.

Two operational notes: the fallback needs the bucket CORS rule described in
spec 273's quickstart (browsers block the direct PUT without it), and a local
setup without the `GKPS_R2_*` variables refuses the save with a named-cause
error instead of saving an entry whose bytes exist nowhere. The Media
Library tab still requires the companion — picking an existing local file is
impossible while it is unreachable; upload instead.

## Adding files from a link

The Media Library page's Add from link button (beside Transfers) downloads a file straight
into this computer's library, so nobody has to fetch it elsewhere first and then upload it.
Paste a YouTube, Google Drive, or direct HTTPS file link and choose Get info: the companion
parses the link and the modal previews what it found — for Drive and direct links the
declared filename, type, and size; for YouTube the title and the format it will download
(the best quality estimating at most 200 MB). Begin download hands the work to the companion
and closes the modal; follow the job in Transfers, where link downloads show their service
(Google Drive, YouTube, Direct link), the source link, and progress. Closing the modal — or
the page — does not stop the download; a companion restart marks it failed, and starting it
again from the link retries from zero.

The same rules as an upload then decide: the download aborts as failed the moment it passes
200 MB, and the finished bytes must pass the companion's content-signature check before
anything is saved — a Drive virus-scan or sign-in page, for instance, is refused as an
unsupported type, not filed as a video. A file that passes lands in the library like any
upload (identical bytes already present are reused) and can be attached to service entries
from then on. Declared or estimated sizes in the preview are advisory only; the streamed
byte count and the signatures are binding.

Limits of the first version: Google Drive folder links are refused (copy a link to the file
itself); Drive files must be shared "anyone with the link" — private shares cannot be
fetched without credentials, which the companion deliberately does not handle. Native
Google Slides, Docs, and Sheets files work from their normal Copy link too: the companion
downloads Google's export of the file (Slides as PPTX, Docs and Sheets as PDF) instead of
the editor page the link opens in a browser. WhatsApp
files still arrive by saving them to the computer and uploading, as there is no per-file
link to paste. Fetching is HTTPS-only and refuses private or loopback destinations, so a
pasted link cannot make the companion probe the local network.

YouTube support rides on yt-dlp (and ffmpeg, to merge separated streams) inside the
companion image. YouTube changes its player often, and a future extraction failure usually
just means yt-dlp is stale: rebuild the stack (`docker compose up -d --build media`) to pick
up the current release. A video no format of which fits in 200 MB, or one that is private,
age-restricted, or member-only, is refused by name while parsing or downloading, with
nothing saved.

## PowerPoint conversion and fonts

A PowerPoint file is converted to a PDF by the companion's own LibreOffice when
the projector first asks for it. How faithful that is depends on two things in
the image: the LibreOffice version, and the faces the deck is set in. Both ship
with the image, so nothing needs installing for the usual decks — Calibri,
Cambria, Arial and Times New Roman are drawn in metric-compatible substitutes
(Carlito, Caladea, Liberation), which keep every word where the deck puts it.

Some decks also use fonts that ship only with Microsoft Office — `Britannic
Bold` and `Berlin Sans FB Demi` are the usual two. They cannot be included in
the image, so the stack reads them from the computer instead.

Started with the launcher (`docker\up.ps1` on Windows, `./docker/up.sh`
elsewhere), the stack mounts the computer's own font directories read-only
beside the image's faces: `C:/Windows/Fonts` and the per-user font folder on
Windows, `/System/Library/Fonts`, `/Library/Fonts` and `~/Library/Fonts` on
macOS, `/usr/share/fonts` and `~/.local/share/fonts` on Linux. A deck set in a
face installed on that computer is converted in the real face, with nothing to
copy. Plain `docker compose up` skips this and draws with the image's
substitutes.

Docker Desktop shares only some host paths, and a path it cannot read appears
to the container as an empty directory rather than an error. The launcher
therefore skips the system-wide directories when the daemon reports itself as
Docker Desktop (`/usr/share/fonts`, `/Library/Fonts`, `/System/Library/Fonts`),
prints which ones it skipped, and tells you where to add them (Docker Desktop →
Settings → Resources → File Sharing). On Windows the whole `C:` drive is shared
by default, so `C:/Windows/Fonts` is used as it is. After starting, the launcher
looks inside the companion once and says so if none of the mounted directories
showed a font — so a silent empty mount cannot pass as success.

A face that is neither installed nor shipped goes in the operator's folder —
`GKPS_FONTS_DIR`, which defaults to `.fonts/` inside the project and is
gitignored. A file placed there wins over the computer's own copy of the same
family. The launcher still reads `~/.local/share/gkps-fonts` on a computer that
has it.

Restart the companion after adding a file: `docker compose up -d media`.

The companion re-scans that directory on start, and a deck converted before the
fonts arrived is converted again the next time it is projected — the derivative
is keyed on the renderer's version and its fonts, not on the file alone. If the
directory is missing or empty, conversion works as before.

To see what the image currently draws for each family, run:

```sh
docker compose exec media python -m multimedia.slide_fonts
```

## Temporary online sharing with Cloudflare R2

Create a private R2 Standard bucket and an R2 S3 API token restricted to that
bucket with Object Read & Write. In Vercel Production set
`GKPS_R2_ACCOUNT_ID`, `GKPS_R2_BUCKET`, `GKPS_R2_ACCESS_KEY_ID`, and
`GKPS_R2_SECRET_ACCESS_KEY` on the Django deployment. Set the same variables in
a computer's local `.env` only when its local Django server needs to share or
retrieve files through R2. The companion never receives these credentials: it
receives a signed URL for one file from Django and transfers bytes directly to
R2. Keep the bucket private; do not enable a public `r2.dev` URL.

Local Compose writes under `temporary-media/development/` in the configured
bucket. Production uses `temporary-media/` unless `GKPS_R2_PREFIX` overrides
it. For a shared bucket, set production to `temporary-media/production` so
both deployments have separate cleanup scope. The SQLite companion volume
keeps transfer history and unfinished retry plans when browsers close. A
companion process restart marks interrupted transfers failed. On the next
visit, the browser refreshes the list of eligible today/future files. Missing
files still available online download automatically; past and undated services
show a manual download action. An automatic failure retries with backoff from
five seconds to five minutes until the file succeeds or online access expires.

An upload has one attempt. When its one-hour signed URL expires or a network
error occurs, the transfer is marked failed and the operator can share the
file again. The server marks a file online only after R2 confirms the expected
size. The receiving companion verifies the SHA-256 fingerprint before adding
the file to its local library. Online availability expires seven days after a
successful upload. Configure an R2 object lifecycle rule for the temporary
prefix to delete objects after eight days as a backstop; ensure the rule is
scoped to that prefix, since lifecycle configuration replaces bucket rules.
Django's `/media-library/cloud/cleanup/` Vercel Cron endpoint removes expired
objects and metadata daily. Set a random `CRON_SECRET` in Vercel Production;
Vercel sends it as a bearer token when invoking the cron endpoint. If this is
not set, the endpoint refuses cleanup and only the R2 lifecycle rule clears
objects. Cloudflare's R2 free tier is not an unlimited budget: monitor stored
GB, request counts, and egress policies in the R2 dashboard.

For a credential rotation, create a new bucket-scoped R2 S3 API token, update
the four Vercel values and any local `.env` values, deploy/restart Django, and
then revoke the old token. Browser tabs and companions do not need the raw
secret. For a smoke test, use a non-sensitive small file: share it from one
computer, wait for the online indicator, open a today/future service using it
on a second computer, confirm the downloaded fingerprint and transfer history,
then run the cleanup command in a staging environment after advancing an
expired test share. Keep the production cleanup job and bucket lifecycle rule
pointing only at the intended prefix.

Run `python manage.py check_media_r2` from the Django environment to check
bucket access without printing credentials. Run `python manage.py check_media_r2
--smoke` before enabling production sharing: it writes, reads, verifies, and
deletes one small object under the configured prefix. The smoke test is
opt-in because it mutates the bucket.

In the Cloudflare dashboard, open R2 object storage → the private bucket →
Settings → Object lifecycle rules, add an expiration rule for the exact
`GKPS_R2_PREFIX` followed by `/`, and set deletion after eight days. Review
existing rules before saving. Bucket lifecycle management needs Cloudflare
bucket-management permission in addition to the bucket-scoped S3 object token;
that object token alone is not a way to configure the rule.
