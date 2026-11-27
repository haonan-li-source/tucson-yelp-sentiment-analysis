"""Privacy-conscious analysis of Tucson restaurant reviews from Yelp.

The script reads a user-provided CSV, computes review sentiment, evaluates a
small descriptive rating model, and creates customer-level cluster summaries.
It never writes review text or user identifiers to disk.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from nltk.sentiment import SentimentIntensityAnalyzer
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.metrics import silhouette_score
from sklearn.model_selection import KFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from textblob import TextBlob


REQUIRED_COLUMNS = {
    "user_id",
    "stars_review",
    "useful",
    "funny",
    "cool",
    "text",
    "date",
}
NUMERIC_COLUMNS = ["stars_review", "useful", "funny", "cool"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze a locally obtained Tucson Yelp review subset."
    )
    parser.add_argument("--input", type=Path, required=True, help="Path to the CSV.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results"),
        help="Directory for aggregate tables and figures (default: results).",
    )
    parser.add_argument(
        "--min-customer-reviews",
        type=int,
        default=2,
        help="Minimum reviews required for customer clustering (default: 2).",
    )
    return parser.parse_args()


def load_reviews(path: Path) -> pd.DataFrame:
    """Load only the fields required for analysis and validate their types."""
    header = pd.read_csv(path, nrows=0)
    missing = REQUIRED_COLUMNS.difference(header.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    reviews = pd.read_csv(path, usecols=sorted(REQUIRED_COLUMNS))
    for column in NUMERIC_COLUMNS:
        reviews[column] = pd.to_numeric(reviews[column], errors="coerce")
    reviews["date"] = pd.to_datetime(reviews["date"], errors="coerce")
    reviews["text"] = reviews["text"].fillna("").astype(str)
    reviews = reviews.dropna(subset=["user_id", "stars_review", "date"])
    reviews[NUMERIC_COLUMNS] = reviews[NUMERIC_COLUMNS].fillna(0)
    return reviews


def add_sentiment(reviews: pd.DataFrame) -> pd.DataFrame:
    """Compute sentiment and remove review text immediately afterward."""
    analyzer = SentimentIntensityAnalyzer()

    def score(text: str) -> tuple[float, float, float]:
        vader = analyzer.polarity_scores(text)["compound"]
        textblob = TextBlob(text).sentiment
        return vader, float(textblob.polarity), float(textblob.subjectivity)

    scores = reviews["text"].map(score)
    reviews[["vader_compound", "textblob_polarity", "textblob_subjectivity"]] = (
        pd.DataFrame(scores.tolist(), index=reviews.index)
    )
    return reviews.drop(columns="text")


def build_customer_clusters(
    reviews: pd.DataFrame, min_reviews: int
) -> tuple[pd.DataFrame, pd.DataFrame, float]:
    """Aggregate by user in memory, then return only anonymous cluster outputs."""
    if min_reviews < 1:
        raise ValueError("--min-customer-reviews must be at least 1")

    customers = reviews.groupby("user_id").agg(
        review_count=("stars_review", "size"),
        mean_rating=("stars_review", "mean"),
        mean_sentiment=("vader_compound", "mean"),
        total_useful=("useful", "sum"),
        total_funny=("funny", "sum"),
        total_cool=("cool", "sum"),
    )
    customers = customers.loc[customers["review_count"] >= min_reviews].copy()
    # Deliberately discard the user identifier before modeling or returning data.
    customers = customers.reset_index(drop=True)
    if len(customers) < 8:
        raise ValueError(
            "Too few eligible customers for clustering; lower the minimum-review threshold."
        )

    features = [
        "review_count",
        "mean_rating",
        "mean_sentiment",
        "total_useful",
        "total_funny",
        "total_cool",
    ]
    n_clusters = min(4, max(2, len(customers) // 20))
    scaled = StandardScaler().fit_transform(customers[features])
    model = KMeans(n_clusters=n_clusters, n_init=20, random_state=42)
    customers["cluster"] = model.fit_predict(scaled)
    silhouette = float(silhouette_score(scaled, customers["cluster"]))

    summary = (
        customers.groupby("cluster")
        .agg(
            customer_count=("review_count", "size"),
            mean_review_count=("review_count", "mean"),
            mean_rating=("mean_rating", "mean"),
            mean_sentiment=("mean_sentiment", "mean"),
            mean_total_useful=("total_useful", "mean"),
            mean_total_funny=("total_funny", "mean"),
            mean_total_cool=("total_cool", "mean"),
        )
        .reset_index()
        .round(4)
    )
    return customers, summary, silhouette


def compare_rating_models(reviews: pd.DataFrame) -> pd.DataFrame:
    """Compare a small baseline with a sentiment-augmented descriptive model."""
    baseline_columns = ["useful", "funny", "cool"]
    augmented_columns = baseline_columns + ["vader_compound"]
    target = reviews["stars_review"]
    folds = KFold(n_splits=5, shuffle=True, random_state=42)
    rows: list[dict[str, float | str]] = []
    for name, columns in [
        ("engagement_baseline", baseline_columns),
        ("engagement_plus_vader", augmented_columns),
    ]:
        scores = cross_val_score(
            LinearRegression(), reviews[columns], target, cv=folds, scoring="r2"
        )
        rows.append(
            {
                "model": name,
                "cv_r2_mean": float(scores.mean()),
                "cv_r2_std": float(scores.std()),
            }
        )
    return pd.DataFrame(rows).round(6)


def save_tables(
    reviews: pd.DataFrame,
    cluster_summary: pd.DataFrame,
    model_comparison: pd.DataFrame,
    output: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    rating_summary = (
        reviews.groupby("stars_review")
        .agg(
            review_count=("stars_review", "size"),
            mean_vader=("vader_compound", "mean"),
            median_vader=("vader_compound", "median"),
            mean_textblob=("textblob_polarity", "mean"),
        )
        .reset_index()
        .round(4)
    )
    monthly = (
        reviews.assign(month=reviews["date"].dt.to_period("M").astype(str))
        .groupby("month")
        .agg(review_count=("stars_review", "size"), mean_vader=("vader_compound", "mean"))
        .reset_index()
        .round(4)
    )
    rating_summary.to_csv(output / "sentiment_by_rating.csv", index=False)
    monthly.to_csv(output / "monthly_sentiment.csv", index=False)
    cluster_summary.to_csv(output / "customer_cluster_summary.csv", index=False)
    model_comparison.to_csv(output / "model_comparison.csv", index=False)
    return rating_summary, monthly


def save_figures(
    reviews: pd.DataFrame,
    cluster_summary: pd.DataFrame,
    monthly: pd.DataFrame,
    figures: Path,
) -> None:
    sns.set_theme(style="whitegrid")

    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.countplot(data=reviews, x="stars_review", color="#4472C4", ax=ax)
    ax.set(title="Review Rating Distribution", xlabel="Star rating", ylabel="Reviews")
    fig.tight_layout()
    fig.savefig(figures / "rating_distribution.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.boxplot(data=reviews, x="stars_review", y="vader_compound", color="#9DC3E6", ax=ax)
    ax.set(
        title="VADER Sentiment by Star Rating",
        xlabel="Star rating",
        ylabel="VADER compound score",
    )
    fig.tight_layout()
    fig.savefig(figures / "sentiment_by_rating.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    scatter = ax.scatter(
        cluster_summary["mean_sentiment"],
        cluster_summary["mean_rating"],
        s=cluster_summary["customer_count"] * 12,
        c=cluster_summary["cluster"],
        cmap="viridis",
        alpha=0.8,
        edgecolor="white",
        linewidth=0.8,
    )
    for row in cluster_summary.itertuples(index=False):
        ax.annotate(
            str(row.cluster),
            (row.mean_sentiment, row.mean_rating),
            ha="center",
            va="center",
            fontsize=9,
            color="white" if int(row.cluster) in {0, 1, 2} else "black",
            fontweight="bold",
        )
    ax.set(
        title="Customer Cluster Profiles (Bubble Area = Customer Count)",
        xlabel="Mean VADER sentiment",
        ylabel="Mean star rating",
    )
    scatter.set_clip_on(False)
    fig.tight_layout()
    fig.savefig(figures / "customer_clusters.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(monthly["month"], monthly["mean_vader"], color="#2F5597", linewidth=1.5)
    tick_step = max(1, len(monthly) // 10)
    ax.set_xticks(np.arange(0, len(monthly), tick_step))
    ax.tick_params(axis="x", rotation=45)
    ax.set(
        title="Monthly Average Review Sentiment",
        xlabel="Month",
        ylabel="Mean VADER compound score",
    )
    fig.tight_layout()
    fig.savefig(figures / "monthly_sentiment.png", dpi=180)
    plt.close(fig)


def main() -> None:
    args = parse_args()
    output = args.output.resolve()
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)

    reviews = add_sentiment(load_reviews(args.input.resolve()))
    customers, cluster_summary, silhouette = build_customer_clusters(
        reviews, args.min_customer_reviews
    )
    model_comparison = compare_rating_models(reviews)
    _, monthly = save_tables(reviews, cluster_summary, model_comparison, output)
    save_figures(reviews, cluster_summary, monthly, figures)

    baseline_r2 = float(model_comparison.loc[0, "cv_r2_mean"])
    sentiment_r2 = float(model_comparison.loc[1, "cv_r2_mean"])
    summary = {
        "review_rows_analyzed": int(len(reviews)),
        "eligible_customers_clustered": int(len(customers)),
        "minimum_reviews_per_customer": int(args.min_customer_reviews),
        "cluster_count": int(customers["cluster"].nunique()),
        "cluster_silhouette_score": round(silhouette, 6),
        "baseline_cv_r2": round(baseline_r2, 6),
        "sentiment_augmented_cv_r2": round(sentiment_r2, 6),
        "cv_r2_difference": round(sentiment_r2 - baseline_r2, 6),
        "privacy_note": "No review text or user identifier is written to the output.",
    }
    (output / "analysis_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
