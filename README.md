# Predicting Player Churn in League of Legends

Can two weeks of play predict who quits ranked? This project looks at a 75,000-player multi-region mid-rank dataset from Riot Games' public API and follows them for 60 days. It trains models to flag the players most likely to stop playing and provides insight to which players are high churn risk.

**[Open the full analysis notebook →](LOL_Churn_Project.ipynb)**

![Animated summary of the project: study design, who churns, churn by region, what predicts churn, model comparison and churn by risk decile](animation/churn_story.gif)

*The project in under a minute. [Watch the full-quality video](animation/ChurnStory.mp4) · made with [Manim](https://www.manim.community/) ([script](animation/churn_animation.py)).*

## Key results

| | |
|---|---|
| **Players** | 74,174 Gold-level ranked players across 4 regions (15 servers), after removing 826 rows with missing values |
| **Churn** | 6.4% played no ranked solo games in the 60 days after the observation window |
| **Best models** | LightGBM (ROC AUC **0.820**) and random forest (0.819), effectively tied; logistic regression 0.803 |
| **Cross-validated** | 5-fold ROC AUC: LightGBM 0.818 ± 0.007, random forest 0.816 ± 0.008, logistic regression 0.802 ± 0.009 |
| **Targeting** | The riskiest 10% of players churned at **25.5%**, **4.0×** the average rate; the model predicted 26.2% |
| **Strongest signal** | Days since last game: on its own it reaches ROC AUC **0.793**, so the full models add only about 0.03 |

**Takeaway:** churn is about activity, not skill. Players fade out before they quit, and how recently someone played matters far more than how well they play.

<!-- To show a chart here, save it from the notebook (e.g. fig.savefig("images/churn_by_decile.png", dpi=200, bbox_inches="tight", facecolor="white")),
upload it to an images/ folder, and delete these comment markers:
![Churn rate by predicted-risk decile](images/churn_by_decile.png)
-->

## The question and the design

Players were seeded from a two week period, and we use these seeds to collect names of players who play actively during the cohort window by looking at their teammates and opponents. Afterwards, we keep track of their activity in that period for the model input. For the output, we watch that player's activity for the 60 days after the period. The 60 day period is not included in the model input to prevent data leakage.

| Period | Dates (2026) | Used for |
|---|---|---|
| Observation window | 15 – 29 July | Features: activity, win rate, KDA, losing streaks, champion and role variety |
| Follow-up window | 29 July – 27 September | Label: churned = no ranked solo games in these 60 days |

## Findings

### Who churns

| | Stayed | Churned |
|---|---|---|
| Games played in the two weeks | 39.4 | 19.8 |
| Different champions played | 4.6 | 3.6 |
| Different roles played | 2.2 | 1.9 |
| Win rate | 0.491 | 0.469 |

Churned players played about half as many games. Win rate, KDA and losing streaks barely differ: their correlations with churn are all close to zero.

### Churn by region

| Region | Churned within 60 days |
|---|---|
| Southeast Asia | 7.1% |
| Europe | 6.7% |
| Asia | 5.8% |
| Americas | 5.7% |

The differences are small but consistent.

### What predicts churn

Days since last game is by far the strongest signal. It has the highest correlation with churn (0.30), and in the LightGBM model its importance is about 3.7 times that of the next most important feature, games played in the two weeks.

### Model performance (test set)

| Model | ROC AUC | PR AUC |
|---|---|---|
| LightGBM | 0.820 | 0.233 |
| Random forest | 0.819 | 0.234 |
| Logistic regression | 0.803 | 0.225 |
| Days since last game only | 0.793 | 0.222 |
| No skill (guessing) | 0.500 | 0.063 |

Split into deciles by predicted risk, the riskiest 10% of test players churned at 25.5% (4.0× the 6.3% average), while the lowest-risk half churned at about 2% or less. Predicted and actual churn rates matched closely in every decile, so the model's probabilities can be taken at face value.

## Methods

**Data pipeline** ([`lol_churn_data_collection.ipynb`](lol_churn_data_collection.ipynb))
- Requests data from 4 different regions to reduce the time needed to collect data.
- Data collected writes to SQLite and only does the work that's missing, making sure the code doesn't break when the API key expires.
- Can be run in pilot mode to test code on a small dataset before doing a full run.

**Features (13):** games played and observed, win rate (remakes excluded), KDA, CS per minute, game length, share of very short games, early surrenders, champion and role variety, losing streak at the end of the window, days since last game, and days between first and last game. `horizon_games`, which defines the label, is excluded.

**Models and evaluation** ([`LOL_Churn_Project.ipynb`](LOL_Churn_Project.ipynb))
- Stratified 60/20/20 train, validation and test split. LightGBM uses the validation set for early stopping on log loss; the test set is used once, at the end.
- LightGBM, random forest and logistic regression, compared on ROC AUC and PR AUC against a no-skill baseline and a one-feature baseline.
- 5-fold stratified cross-validation to check that the comparison holds beyond one split.
- Correlation analysis, LightGBM feature importance, and churn rate by predicted-risk decile.

**Tools:** Python, pandas, NumPy, scikit-learn, LightGBM, matplotlib, seaborn, SQLite, requests, Jupyter.

## How to run it

1. **Collect the data** with `lol_churn_data_collection.ipynb`:
   ```bash
   pip install pandas requests pyarrow
   ```
   Get an API key from the [Riot Developer Portal](https://developer.riotgames.com/) and set it as the `RIOT_API_KEY` environment variable. The notebook asks for it if it isn't set; never paste it into a cell. Optionally set `PUUID_SALT` to a secret value, so exported player IDs can't be traced back to players. Set `PILOT = True` in section 1 for a quick 400-player test run, then `PILOT = False` for the full run. With a personal key the full run can take days; progress is saved to SQLite, so it can be stopped and resumed. It produces `lol_churn_gold_dataset.parquet`.
2. **Run the analysis** with `LOL_Churn_Project.ipynb`, in the same folder as the dataset:
   ```bash
   pip install pandas numpy matplotlib seaborn scikit-learn lightgbm pyarrow
   ```

The collected data isn't included in this repository, because it contains player identifiers.

## Limitations

- **"Churned" means stopped playing ranked solo on that account in that region.** Switching modes, accounts or regions looks the same as quitting.
- **Frequent players are over-represented.** Players are sampled from matches, so heavy players are more likely to be picked; about three-quarters played more than 17 ranked games in the two weeks. Results may not hold for casual players.
- **Only looks at a small rank window.** Players span from silver to platinum, with a high concentration of them in gold.
- **One cohort.** A second window from another part of the season would test whether the findings hold over time.
- **Associations, not causes.** The model finds who is at risk; finding out what brings players back would need a controlled experiment.

## Next steps

- Test the model on a cohort from a different month.
- Add trend features, such as games in week 2 compared with week 1.
- Model *when* players churn, not just whether, with a Cox survival model.

## Repository contents

| File | What it is |
|---|---|
| `lol_churn_data_collection.ipynb` | Collects the data from the Riot API and builds the dataset |
| `LOL_Churn_Project.ipynb` | Analysis, models and results |
| `animation/` | Manim script for the animated summary, plus the rendered video and GIF |
| `.gitignore` | Keeps the database, data exports and logs out of the repository |

---

Author: Cameron Eggleston · [Portfolio](https://cameroneggleston.github.io)

I chose the question and ran the multi-day data collection across four regions, but Claude (AI) wrote most of the data-collection pipeline. My first version of the analysis also leaned heavily on AI, so I rewrote it myself to make sure I understood every step, and this notebook is that rewrite. Claude also helped with debugging and editing this write-up, and every number here comes directly from the notebook outputs.

*This project isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.*
