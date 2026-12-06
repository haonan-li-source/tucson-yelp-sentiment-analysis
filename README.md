# Tucson Yelp Review Sentiment and Customer Profiles

[中文说明](README.zh-CN.md)

This course consulting project studies how review language, star ratings, and engagement signals describe restaurant experiences in Tucson. It focuses on two implemented tasks: review-level sentiment analysis and anonymous customer-level clustering.

## What this repository does

- Scores locally supplied review text with VADER and TextBlob.
- Summarizes sentiment by star rating and month.
- Aggregates repeat reviewers in memory and clusters their rating, sentiment, and engagement profiles.
- Compares a small engagement-only rating model with the same model plus VADER sentiment using five-fold cross-validation.
- Exports only aggregate tables, model metrics, and de-identified figures.

The analysis intentionally omits word clouds and “top review” displays because they can expose phrases from individual reviews.

## Verified results from the course subset

The included outputs were generated from the original 2,000-row Tucson course subset:

| Check | Result |
|---|---:|
| Reviews analyzed | 2,000 |
| Repeat reviewers clustered (at least 2 reviews) | 134 |
| Customer clusters | 4 |
| Silhouette score | 0.387 |
| Engagement-only mean CV R² | 0.092 |
| Engagement + VADER mean CV R² | 0.370 |
| Difference in mean CV R² | 0.278 |

The R² comparison is descriptive predictive evidence for this subset. No hypothesis test of the model difference is reported, and the comparison does not establish that sentiment causes rating changes.

![Sentiment by star rating](results/figures/sentiment_by_rating.png)

![Anonymous customer clusters](results/figures/customer_clusters.png)

## Project materials

- [Course poster (PDF)](https://haonan-li-source.github.io/lihaonan.github.io/assets/papers/tucson-yelp-course-poster.pdf)

## Run locally

```bash
python -m venv .venv
```

Activate the environment, then install dependencies:

```bash
python -m pip install -r requirements.txt
python -m nltk.downloader vader_lexicon
```

Obtain the data under Yelp's current terms and place the local subset at `data/tucson_restaurants_yelp.csv`. Then run:

```bash
python analysis.py --input data/tucson_restaurants_yelp.csv --output results
```

See [data/README.md](data/README.md) for the expected columns and privacy rules.

## Repository structure

```text
.
├── analysis.py
├── data/
│   └── README.md
├── results/
│   ├── analysis_summary.json
│   ├── customer_cluster_summary.csv
│   ├── model_comparison.csv
│   ├── monthly_sentiment.csv
│   ├── sentiment_by_rating.csv
│   └── figures/
├── README.md
├── README.zh-CN.md
└── requirements.txt
```

## Privacy and reproducibility

The analysis uses a 2,000-row Tucson restaurant subset derived from the Yelp Open Dataset. The code reproduces the included aggregate results with the same subset; a newly created Tucson sample may produce different counts, clusters, and model metrics. Public outputs contain only aggregate statistics and de-identified figures.

The script reads `user_id` and review text only for in-memory aggregation and scoring. It never writes either field to the results directory.

## Team contribution

This was a two-person course project. My primary responsibility was poster writing and layout, and I also contributed to code, data preparation, analysis, interpretation, and presentation. The original course materials preserve complete authorship. All included outputs are aggregate and de-identified.

## Scope and limitations

- The project is exploratory and descriptive, not causal.
- The clusters are sensitive to the selected features, scaling, sample, and number of clusters.
- Sentiment tools may miss sarcasm, mixed sentiment, cultural context, and domain-specific language.
- Ratings and engagement counts are platform-specific behavioral signals.
- No restaurant-ranking or suggestion model is included.

## Data source

Yelp. *Yelp Open Dataset*. Access the dataset and current usage terms through the [official dataset page](https://business.yelp.com/data/resources/open-dataset/).

No reuse license is granted for the team-authored course materials in this repository unless both contributors approve one.
