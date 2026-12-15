# lol-churn-prediction — core

Portfolio data-science project: predict which Gold-level LoL ranked players churn (0 ranked solo games in 60 days after a 2-week observation window). No package/src tree; work lives in 2 notebooks + 1 Manim script.

## Source map
- `lol_churn_data_collection.ipynb` — Riot API crawler -> SQLite -> `lol_churn_gold_dataset.parquet`. Parallel per region (4 routing hosts), resumable, `PILOT` mode. Details: `mem:data_collection`.
- `LOL_Churn_Project.ipynb` — analysis + models (LightGBM, random forest, logistic regression), CV, risk deciles. Rewritten by hand by the author; keep it readable, step-by-step.
- `animation/churn_animation.py` — Manim `ChurnStory` scene; renders `animation/ChurnStory.mp4` + `churn_story.gif` shown in README.
- `README.md` — the public write-up; its numbers must match notebook outputs.

## Invariants
- Data is NOT in the repo (contains player IDs): `*.db`, `*.parquet`, dataset csv/json, `lol_churn.log`, `.env` are gitignored. Never commit them.
- Every number in README and in the constants at top of `churn_animation.py` is copied from `LOL_Churn_Project.ipynb` outputs. If analysis results change, update all three together.
- `horizon_games` defines the label -> never a model feature (leakage). Follow-up window is never used for features.
- Windows (2026): observation 15–29 Jul, follow-up 29 Jul–27 Sep. Analysis converts ms timestamps to days relative to cohort end (1,785,283,200 s epoch).
- Secrets: Riot key only via `RIOT_API_KEY` env var / getpass; optional `PUUID_SALT` hashes exported player IDs. Never write either into a cell.

Further: stack `mem:tech_stack`, commands `mem:suggested_commands`, style `mem:conventions`, done-checklist `mem:task_completion`.
