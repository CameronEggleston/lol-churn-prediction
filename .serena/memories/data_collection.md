# Data collection notebook

- One `RiotClient` with one rate limiter per host; limits parsed from `X-App-Rate-Limit` header (works for personal and production keys). 429 -> block host for `Retry-After`.
- Rejected key pauses all threads (`client.key_ok` cleared); recover in a new cell with `set_key(getpass(...))` — do not restart the run.
- All state in one SQLite DB (tables incl. `seeds`, `seed_done`, matches, players with `selected`). Stages are idempotent and only do missing work, so `start()` / `stop()` can be repeated safely.
- Per-region pipeline: seed (Gold ladder pages 1–2 + random later pages) -> harvest teammates/opponents -> sample -> label (follow-up window) -> features.
- `PILOT = True` uses a separate DB and ~400 players; switch to `False` for the full multi-day run.
- `workers_per_route`: 1 for a personal key, ~8 for a production key.
