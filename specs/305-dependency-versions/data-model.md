# Data model: dependency versions on supported releases

None. This slice changes dependency pins and adds an update policy. It adds no model, field, migration, table or schema, and no existing row's shape changes.

`manage.py makemigrations --dry-run --check` is expected to report no changes; if it reports any, that is a finding for `analysis.md`, not an accepted part of the slice.