# Contracts: dependency versions on supported releases

none.

The slice changes no external interface: no endpoint, serialiser, template, static asset or CLI contract is added, removed or renamed. A dependency bump can alter library behaviour behind those interfaces, and that risk is handled by the verification set (SC-001/SC-002) rather than by a contract file. If the suite shows an observable API or response change, it becomes a finding in `analysis.md` and, if accepted, a new requirement rather than a silent contract change.