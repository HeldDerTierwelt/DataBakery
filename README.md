# Sales Forecasting for a Bakery Branch

## Description

We forecast daily revenue for six product groups at one bakery. Card 01 is the historical mean for the product group, weekday and month. Card 02 is the first linear regression, fitted separately per group.

## For the operations manager

Plan bread and rolls separately because their sales patterns differ on weekdays and holidays. In the validation year, average absolute percentage error fell from 22.04% for the usual sales by weekday and month to 19.88% for the first linear model and 18.19% for the combined model. We saw only one Kiel Week that year, so we cannot tell whether the improvement during the event will repeat, and sales records do not show when products sold out.

## Week 6 validation results

Combined Card 07 remains the selected model by exception, not a final Kaggle decision. Its MAPE by group: Bread 18.09%, Rolls 13.02%, Croissants 18.10%, Confectionery 23.20%, Cakes 13.64%, Seasonal bread 49.47%.

The [Week 6 comparisons](experiments/LOG.md) keep Card 02's straight trend and compare against combined 07. The original numbered notebooks document the sequential experiments. Run the new notebooks from the repository root after setup:

```sh
uv run jupyter nbconvert --execute --to notebook --inplace 3_Model/Alexander-log-target.ipynb 3_Model/Alexander-holidays.ipynb 3_Model/Zhouling-kiel-week.ipynb 3_Model/Zhouling-weekday-holidays.ipynb
```

Validation uses August 2017 through July 2018. The notebooks write [metrics and predictions](3_Model/output/week6/); local Kaggle exports require the competition test file in `data/kaggle/test.csv`.

## Documentation

1.  [**Data Import and Preparation**](0_DataPreparation/)
2.  [**Dataset Characteristics (Barcharts)**](1_DatasetCharacteristics/)
3.  [**Baseline Model**](2_BaselineModel/)
4.  [**Model Definition and Evaluation**](3_Model/)
5.  [**Presentation**](4_Presentation/README.md)

## Data

The sales, weather and Kiel Week data are documented in the [course resources repository](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md). Load them directly from there, e.g.:

```python
import pandas as pd

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
sales = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv")
```

Schleswig-Holstein holiday indicators use [holidays](https://github.com/vacanza/holidays) and calendar rules for Easter/Whit Sunday, Christmas Eve and New Year's Eve. See [decisions](DECISIONS.md).

## Setup

This repository uses [uv](https://docs.astral.sh/uv/). To reproduce the results, clone the repository and run `uv sync`; then select the Python interpreter from `.venv` as kernel for the notebooks. Add packages with `uv add <package>` so that `pyproject.toml` and `uv.lock` stay up to date for the whole team.

### Agent skills

The project uses the [agentic data science skills](https://github.com/steffen74/agentic-data-science) (`/setup-ds-project`, `/grill-question`, `/explore-data`, …).

- **Claude Code (CLI or VS Code extension):** nothing to install. When you open this folder for the first time, Claude Code asks whether you trust it: answer **yes**. The repository’s `.claude/settings.json` then loads the skills as a plugin and keeps them up to date with each new release. If the skills do not show up, check that VS Code is not in Restricted Mode and restart Claude Code.
- **GitHub Copilot, Codex, Cursor or another agent:** install the skills into this repository once with `npx skills@latest add steffen74/agentic-data-science` (needs [Node.js](https://nodejs.org/) 22.20 or newer) and commit them, so the whole team has them. If the installer asks which agents to install for, leave out Claude Code: it already gets the skills from the plugin. This makes a copy: run the command again when a new version is announced in the course room.


## Cover Image

[Replace `CoverImage/cover_image.png` with an image that represents your project.]

![Cover image](CoverImage/cover_image.png)
