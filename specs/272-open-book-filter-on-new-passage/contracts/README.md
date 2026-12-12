# Contracts: Open the book filter on a new passage

**Spec**: `specs/272-open-book-filter-on-new-passage/spec.md`

## Interfaces exposed by this slice

none — <reason>

This slice changes a client-side initial state in an existing form. It adds no endpoint,
URL, schema, event or public contract. The existing endpoints, forms, hidden selects and
posted values are untouched; the `openBookFilter` option is an internal argument to the
form's existing wire function, not an interface.

## Not exposed

The form's internal `wire(content, options)` option object is not part of any external
contract; it carries one flag (`openBookFilter`) from the initial load to the existing book
picker. No caller outside the app consumes it, and its absence (a 400 re-render) is the
normal closed path.