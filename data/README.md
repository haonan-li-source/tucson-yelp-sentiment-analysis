# Data access and privacy

The course project used a Tucson restaurant subset derived from the [Yelp Open Dataset](https://business.yelp.com/data/resources/open-dataset/).

Expected columns:

| Column | Use |
|---|---|
| `user_id` | In-memory customer aggregation only; never exported |
| `stars_review` | Review-level outcome and summaries |
| `useful`, `funny`, `cool` | Engagement features |
| `text` | In-memory TextBlob and VADER scoring; never exported |
| `date` | Monthly aggregation |

For a local run, place the file at `data/tucson_restaurants_yelp.csv`, or pass another path with `--input`.

The analysis outputs only aggregate tables, model-level metrics, and figures. It does not save review text, `user_id`, `review_id`, `business_id`, restaurant names, or other record-level identifiers.
