# Commands

- Install collection deps: `pip install pandas requests pyarrow`
- Install analysis deps: `pip install pandas numpy matplotlib seaborn scikit-learn lightgbm pyarrow`
- Run collection: set `RIOT_API_KEY` (and optionally `PUUID_SALT`) in env, open `lol_churn_data_collection.ipynb`.
- Run analysis: `LOL_Churn_Project.ipynb` in the same folder as `lol_churn_gold_dataset.parquet`.
- Execute a notebook headless: `jupyter nbconvert --to notebook --execute --inplace <nb>.ipynb` (needs the dataset; it is not in the repo).
- Render animation (from `animation/`): `manim -ql churn_animation.py ChurnStory` (preview), `manim -qh churn_animation.py ChurnStory` (final). GIF is produced separately from the mp4.
