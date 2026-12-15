# When a task is done

- No linter, formatter, type checker or test suite is configured.
- Notebook edits: re-run affected cells (data is local only) and ensure outputs and markdown numbers agree; clear stray outputs containing player IDs or keys before committing.
- If any result changes, update `README.md` and the constants in `animation/churn_animation.py`, then re-render the animation.
- `git status` must show no data files (`*.db`, `*.parquet`, logs, `.env`).
