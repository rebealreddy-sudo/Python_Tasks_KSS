"""
IGN Game Reviews – Data Analysis Project
Run: python ign_analysis.py
"""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "ign.csv"

OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# SCENARIO 1: Load and preprocess
df = pd.read_csv(DATA_FILE)

print("\n--- FIRST 5 ROWS ---")
print(df.head())
print("\n--- LAST 5 ROWS ---")
print(df.tail())
print("\nOriginal dataset shape:", df.shape)

df = df.drop(columns=["Unnamed: 0"], errors="ignore")

print("\n--- MISSING VALUES BEFORE CLEANING ---")
print(df[["score", "genre", "platform"]].isna().sum())

# Fill missing values as requested
df["score"] = pd.to_numeric(df["score"], errors="coerce")
df["score"] = df["score"].fillna(df["score"].mean())
df["genre"] = df["genre"].fillna(df["genre"].mode().iloc[0])

# Ensure requested data types
df["score"] = df["score"].astype(float)
for col in ["release_year", "release_month", "release_day"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

print("\n--- MISSING VALUES AFTER CLEANING ---")
print(df[["score", "genre", "platform"]].isna().sum())
print("\n--- DATA TYPES ---")
print(df.dtypes)

df.to_csv(OUTPUT_DIR / "ign_cleaned.csv", index=False)

# SCENARIO 2: Average score by year – line graph
yearly_scores = df.groupby("release_year")["score"].mean().sort_index()
years = yearly_scores.index.to_numpy()
avg_scores = yearly_scores.to_numpy()

plt.figure(figsize=(12, 6))
plt.plot(years, avg_scores, marker="o", linewidth=1.5)
plt.title("Average Game Score Over Years")
plt.xlabel("Release Year")
plt.ylabel("Average Score")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "avg_score_trend.png", dpi=300)
plt.close()

# SCENARIO 3: Top 10 platforms for games with score > 7
high_rated = df[df["score"] > 7]
platform_counts = high_rated["platform"].value_counts().head(10)
platforms = platform_counts.index.to_numpy()
counts = platform_counts.to_numpy()

plt.figure(figsize=(12, 6))
plt.bar(platforms, counts)
plt.title("Top 10 Platforms – Games Scoring Above 7")
plt.xlabel("Platform")
plt.ylabel("Number of Games")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "top_platforms_bar.png", dpi=300)
plt.close()

# SCENARIO 4: Top 5 genres – pie chart
genre_counts = df["genre"].value_counts().head(5)
labels = genre_counts.index.to_numpy()
values = genre_counts.to_numpy()

plt.figure(figsize=(9, 7))
plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
plt.title("Top 5 Game Genres")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "genre_distribution.png", dpi=300)
plt.close()

# SCENARIO 5, PART 1: Feature engineering
df["score_category"] = np.select(
    [df["score"] >= 9, (df["score"] >= 7) & (df["score"] < 9)],
    ["Excellent", "Good"],
    default="Average"
)
df["editors_choice_numeric"] = df["editors_choice"].map({"Y": 1, "N": 0})

# PART 2: NumPy yearly score growth using np.diff()
yearly_scores = df.groupby("release_year")["score"].mean().sort_index()
years = yearly_scores.index.to_numpy()
avg_scores = yearly_scores.to_numpy()
yearly_growth = np.diff(avg_scores)

growth_df = pd.DataFrame({
    "from_year": years[:-1],
    "to_year": years[1:],
    "average_score_change": yearly_growth
})
growth_df.to_csv(OUTPUT_DIR / "yearly_score_growth.csv", index=False)

# PART 3A: Advanced yearly score trend
plt.figure(figsize=(12, 6))
plt.plot(years, avg_scores, marker="o")
plt.title("Average Score Trend by Release Year")
plt.xlabel("Release Year")
plt.ylabel("Average Score")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "score_trend.png", dpi=300)
plt.close()

# PART 3B: Stacked bar chart of score categories per year
category_counts = pd.crosstab(df["release_year"], df["score_category"])
category_order = ["Average", "Good", "Excellent"]
category_counts = category_counts.reindex(columns=category_order, fill_value=0)

ax = category_counts.plot(kind="bar", stacked=True, figsize=(14, 7))
ax.set_title("Game Score Categories by Release Year")
ax.set_xlabel("Release Year")
ax.set_ylabel("Number of Games")
ax.legend(title="Score Category")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "score_category_stacked.png", dpi=300)
plt.close()

# PART 3C: Score histogram
plt.figure(figsize=(10, 6))
plt.hist(df["score"], bins=20, edgecolor="black")
plt.title("Distribution of IGN Game Scores")
plt.xlabel("Score")
plt.ylabel("Number of Games")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "score_distribution.png", dpi=300)
plt.close()

# PART 5: Insights
highest_years = yearly_scores.sort_values(ascending=False).head(5)
high_score_share = (df["score"] >= 7).mean() * 100
choice_rows = df.dropna(subset=["editors_choice_numeric"])
choice_means = choice_rows.groupby("editors_choice_numeric")["score"].mean()
choice_corr = choice_rows[["editors_choice_numeric", "score"]].corr().iloc[0, 1]

insights = []
insights.append("IGN GAME REVIEWS – ANALYSIS INSIGHTS")
insights.append("=" * 42)
insights.append("\nTop 5 years by average score:")
for year, score in highest_years.items():
    insights.append(f"{year}: {score:.2f}")
insights.append(f"\nGames scoring 7 or above: {high_score_share:.2f}%")
if len(yearly_growth):
    positive = int((yearly_growth > 0).sum())
    negative = int((yearly_growth < 0).sum())
    insights.append(f"Year-to-year score increases: {positive}")
    insights.append(f"Year-to-year score decreases: {negative}")
    insights.append(f"Mean year-to-year score change: {yearly_growth.mean():.3f}")
if not choice_means.empty:
    insights.append("\nAverage score by editors_choice (0=N, 1=Y):")
    for choice, score in choice_means.items():
        insights.append(f"{int(choice)}: {score:.2f}")
    insights.append(f"Correlation between editor choice and score: {choice_corr:.3f}")
    insights.append("Correlation is descriptive and does not prove causation.")

(OUTPUT_DIR / "analysis_insights.txt").write_text("\n".join(insights), encoding="utf-8")
print("\n".join(insights))
print(f"\nProject completed. Check the output folder: {OUTPUT_DIR}")
