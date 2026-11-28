# Predicting Player Churn in League of Legends

Can two weeks of play predict who quits ranked? This project builds a 75,000-player dataset from Riot Games' public API, follows every player for 60 days, and trains models to flag the players most likely to stop playing.

**[Open the full analysis notebook →](lol_churn_analysis.ipynb)**

## Key results

| | |
|---|---|
| **Players** | 75,000 Gold-level ranked players, 18,750 in each of 4 regions (15 servers) |
| **Churn** | 6.4% played no ranked solo games in the 60 days after the observation window |
| **Best model** | Gradient boosting, **ROC AUC 0.81** (5-fold cross-validation, ±0.004) |
| **Targeting** | The model's riskiest 10% of players churned at **24.0%**, **4.1×** the average rate |
| **Strongest signal** | Days since last game: **15.3%** churn after a gap of 2.6+ days, against **1.1%** for players active in the final 9 hours |
| **Losing streaks** | 6.6% churn after 3+ straight losses against 5.3% with none, but **4.7% against 5.1%** once win rate is accounted for (difference −0.4 points, 95% CI −1.5 to +0.7): no clear effect |

**Takeaway:** players fade out before they quit. Falling activity predicts churn far better than frustration from losing.

<!-- To show the loss-streak chart, upload streak_vs_churn.png to an images/ folder and delete these comment markers:
![Churn by losing streak, raw vs. adjusted for win rate](images/streak_vs_churn.png)
-->

## The question and the design

Players were observed for two weeks, then checked for any ranked solo games over the next 60 days. Every model input comes from the first period and the label from the second, so nothing from the future leaks into the predictions.

| Period | Dates (2026) | Used for |
|---|---|---|
| Observation window | 15 – 29 July | Features: activity, win rate, KDA, losing streaks, champion and role variety |
| Follow-up window | 29 July – 27 September | Label: churned = no ranked solo games in these 60 days |

**Finding players who quit.** Riot's ladder only lists players who are active now, so sampling from it would miss everyone who left. Instead, the pipeline samples current Gold players as *seeds*, collects everyone they played with or against during the July window, and excludes the seeds themselves. Many of those teammates and opponents have since stopped playing, which is what lets churners appear in the sample.

### Churn by region

| Region | Players | Churned within 60 days |
|---|---|---|
| Southeast Asia | 18,750 | 7.2% |
| Europe | 18,750 | 6.8% |
| Asia | 18,750 | 5.8% |
| Americas | 18,750 | 5.7% |
| **All regions** | **75,000** | **6.4%** |

### What predicts churn

The three strongest predictors in the model are all about activity. Each row compares players at the low end of the range (roughly the bottom quarter) with those at the high end (roughly the top quarter).

| Predictor | Higher-risk group | Lower-risk group |
|---|---|---|
| Days since last game | 15.3% churn (2.6+ days) | 1.1% (played in the final 9 hours) |
| Games played in the two weeks | 12.5% (17 or fewer) | 1.9% (56 or more) |
| Spread of recorded games across the window | 11.0% (within ~3 days) | 2.0% (spread over 9+ days) |

### Model performance

| Group (hold-out players the model never saw) | Churn rate | vs. average |
|---|---|---|
| Riskiest 10% | 24.0% | 4.1× |
| Riskiest 20% | 18.4% | 3.2× |
| Everyone (players with 3+ recorded games) | 5.8% | 1.0× |

## Methods

**Data pipeline**
- Crawls all four of Riot's regional API hosts in parallel, one thread per region, each with its own rate budget.
- Sliding-window rate limiter that reads Riot's `X-App-Rate-Limit` headers, so the same code works with a personal or production key.
- Handles `429 Too Many Requests` with `Retry-After` back-off, and pauses every thread when the API key expires until a new one is supplied.
- Every stage writes to SQLite and only does the work that's missing, so a multi-day run can be stopped and resumed safely.

**Features (13 + region):** games played and observed, win rate (remakes excluded), KDA, CS per minute, game length, share of very short games, early surrenders, champion and role variety, losing streak at the end of the window, days since last game, and days between first and last game.

**Models and evaluation**
- Logistic regression, random forest and gradient boosting, compared with 5-fold stratified cross-validation.
- A 25% hold-out set for ROC and precision-recall curves, calibration, and churn rate by predicted-risk decile.
- Permutation importance to see which features the best model relies on.
- A loss-streak analysis adjusted for win rate by standardising across win-rate bands, with 95% confidence intervals.

**Tools:** Python, pandas, NumPy, scikit-learn, matplotlib, SciPy, SQLite, requests, Jupyter.

## How to run it

1. Install the dependencies:
   ```bash
   pip install pandas requests pyarrow matplotlib scikit-learn scipy
   ```
2. Get an API key from the [Riot Developer Portal](https://developer.riotgames.com/) and set it as the `RIOT_API_KEY` environment variable. The notebook asks for it if it isn't set; never paste it into a cell.
3. Optionally set `PUUID_SALT` to a secret value, so exported player IDs can't be traced back to players.
4. Set `PILOT = True` in section 1 for a quick 400-player test run, then `PILOT = False` for the full run. With a personal key the full run can take days; progress is saved to SQLite, so it can be stopped and resumed.

The collected data isn't included in this repository, because it contains player identifiers.

## Limitations

- **"Churned" means stopped playing ranked solo on that account in that region.** Switching modes, accounts or regions looks the same as quitting.
- **Frequent players are over-represented.** Players are sampled from matches, so heavy players are more likely to be picked; about three-quarters played more than 17 ranked games in the two weeks. Results may not hold for casual players.
- **"Gold" is approximate.** The API only gives a player's current rank, so players were sampled from Gold players' matches rather than checked individually.
- **One cohort.** A second window from another part of the season would test whether the findings hold over time.
- **Associations, not causes.** The model finds who is at risk; finding out what brings players back would need a controlled experiment.

## Repository contents

| File | What it is |
|---|---|
| `lol_churn_analysis.ipynb` | Data collection, analysis and models, with all outputs |
| `.gitignore` | Keeps the database, data exports and logs out of the repository |

---

Author: Cameron Eggleston · [Portfolio](https://cameroneggleston.github.io)

Built with AI coding assistance (Claude). I chose the question, ran the multi-day data collection across four regions, and checked and interpreted the results.

*This project isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.*
