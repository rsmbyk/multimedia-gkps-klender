# Data model: core public operational and discovery endpoints

`none` — this slice adds no models, schema changes, migrations, or persisted state.

Read-only queries used by `/sitemap.xml` (`SITE_INDEXABLE=True` only) read existing fields:

- `bible.Book`: `id`, `number_of_chapters` (ordered by `id`) → `/bible/<id>/` and `/bible/<id>/<chapter>/` for `1..number_of_chapters`.
- `songs.Book`: `id`, `is_deleted` (filtered `is_deleted=False`, ordered by `id`) → `/songs/book/<id>/`.
- `songs.Song`: `id`, `book_id`, `is_deleted`, `modified` (filtered `is_deleted=False, book__is_deleted=False`, ordered by `id`) → `/songs/<id>/` with optional `<lastmod>` from `modified`.

In-memory configuration read at request time:

- `settings.SITE_INDEXABLE` (`bool`, default `False`)
- `settings.MAINTENANCE_MODE` (`bool`, default `False`)
- Repo-root `VERSION` file (`str`)
- Static icon `static/assets/favicon.ico` (multi-size 16×16/32×32/48×48 ICO derived from `static/assets/gkps.png`, `bytes`, cached in-process)
