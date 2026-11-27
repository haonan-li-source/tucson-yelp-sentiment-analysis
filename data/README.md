# Data access and privacy

This repository intentionally does not include the source review CSV.

The course project used a Tucson restaurant subset derived from the [Yelp Open Dataset](https://business.yelp.com/data/resources/open-dataset/). Obtain the dataset under Yelp's current terms, create a local CSV, and do not commit it to this repository.

Expected columns:

| Column | Use |
|---|---|
| `user_id` | In-memory customer aggregation only; never exported |
| `stars_review` | Review-level outcome and summaries |
| `useful`, `funny`, `cool` | Engagement features |
| `text` | In-memory TextBlob and VADER scoring; never exported |
| `date` | Monthly aggregation |

Place your local file at `data/tucson_restaurants_yelp.csv`, or pass another path with `--input`. The `.gitignore` prevents common raw-data formats in this directory from being committed.

The analysis outputs only aggregate tables, model-level metrics, and figures. It does not save review text, `user_id`, `review_id`, `business_id`, restaurant names, or other record-level identifiers.
