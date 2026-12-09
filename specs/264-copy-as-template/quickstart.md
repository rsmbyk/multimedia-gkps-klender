# Quickstart: Copy as template works again

## Run the targeted tests

```bash
DJANGO_DEVELOPMENT_MODE=True DJANGO_SECRET_KEY=test \
  uv run --with-requirements requirements.txt \
  python manage.py test multimedia.web.test_tatib_templates
```

Expected: 51 tests, OK (includes `CopyTemplateTransactionTests.test_copy_works_without_an_outer_transaction`).

## Manual spot check

1. Open a Tata Ibadah in the Edit modal.
2. Click **Copy as template**.
3. Accept the confirmation (default or edited name).
4. Confirm the app lands on the new template (`?mode=template`) with the same entries in order, and the source is unchanged.
