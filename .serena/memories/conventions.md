# Conventions

- Notebooks: markdown header cell before each step explaining what and why in plain first-person language; results stated with the exact numbers printed below.
- Modelling: stratified 60/20/20 train/val/test; LightGBM early-stops on val log loss; test set used once at the end. Compare on ROC AUC + PR AUC vs no-skill and "days since last game only" baselines; 5-fold stratified CV for robustness.
- Win rate excludes remakes. 13 features (see README Methods) — keep README list in sync when features change.
- Animation script: data constants block at top (sourced from notebook), then palette constants, then helper fns (`txt`, `heading`, `bar`), then `ChurnStory` with one method per scene section called from `construct`. One teal-highlighted mark per chart; rest indigo.
- README keeps the AI-assistance disclaimer and Riot legal notice; do not remove.
