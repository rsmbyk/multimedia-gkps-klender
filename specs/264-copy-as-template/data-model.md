# Data model: Copy as template works again

No data-model change.

The fix restores the existing copy behaviour (`reading/R37`): it creates a new `TataIbadah` (template, no date) and copies `ServiceEntry` rows (and legacy items) in order. No fields, tables, or relations change.
