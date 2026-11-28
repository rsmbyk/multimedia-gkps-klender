# Preview: spec 260

The preview is the product itself, served from the slice worktree with the change applied and left
uncommitted. There is no separate copy of the markup or CSS.

| Surface | URL | What to click |
| --- | --- | --- |
| Slice | `http://127.0.0.1:8780/tatib/324/` | From `/`: Tata Ibadah → `Spec 260 — slot titles` → **Use template** → a row's **Set** |
| Base | `http://127.0.0.1:8781/tatib/324/` | Same path; detached worktree at `335e82dd` |

States reachable by hand:

1. `Set` on the text fill-in — Title prefilled `Doa Pembuka`, `readonly`, typing has no effect.
2. `Set` on the media fill-in — Title prefilled `Liturgi`, `readonly`.
3. A failed validation (submit with no file) — Title stays `Liturgi` and locked.
4. Ordinary `+ Text`, `+ Media`, a row's Edit, and a choice's `+ Add option` — blank or own title, editable.
5. **Create** after settling slots — generated rows named after their slots, not the form/option.

`db_url.py` (canonical DB URL), `seed.py` (fixture), `probe.py` (DOM measurements on both servers)
and `check_generate.py` (written rows through the real endpoint) are reproducible from
[`quickstart.md`](../quickstart.md). The servers are plain `runserver` processes; stop them by PID
at the slice's cleanup, never while another session owns the port.
