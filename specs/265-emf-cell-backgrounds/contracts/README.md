# Contracts: a converted deck keeps the fills its pictures paint

**Spec**: `specs/265-emf-cell-backgrounds/spec.md`

## Interfaces exposed by this slice

none — the slice adds no HTTP endpoint, CLI, event, or stored format. It is an internal step in
the existing conversion pipeline.

## Not exposed

The seam is one internal function in `multimedia/local_media.py` (working name
`patch_deck_inputs(input_path)`), called from `slide_pdf` between the temp copy and
`convert()`. It has no callers outside the module and no wire representation; its "interface"
is the fail-safe contract in FR-002 (never raises out of the pipeline — a failure restores the
pristine copy and the conversion proceeds). Tests reach it directly as a pure function over
bytes, which is why no contract file is needed.
