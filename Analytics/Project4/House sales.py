# =====================================================================
#
#    _  _   ___   __  __  ___ 
#   | || | / _ \ |  \/  || __|
#   | __ || (_) || |\/| || _| 
#   |_||_| \___/ |_|  |_||___|
#
#   ==============  PRICE TAGS & PORCHES  ==============
#
#   PROJECT NAME : PRICE TAGS & PORCHES - Decoding House Sale Prices
#   DATASET      : kc_house_data.csv  (21,613 house sales: price, bedrooms,
#                            bathrooms, sqft_living, year built, location ...)
#   TOOLS USED   : Pandas (data), NumPy (maths), Matplotlib (graphs)
#
#   STORY: Every house has a price tag. In this project we clean the house
#          sales data, look at how prices and bedrooms are spread, group the
#          houses into Affordable, Mid Range and Luxury, and finally check:
#          "Which houses are expensive, and how are prices distributed?"
#
#                  /\
#                 /  \        _____
#                /____\      |  _  |
#                | [] |      | | | |
#                |____|______|_|_|_|
#
#   HOW TO RUN : keep this main.py and kc_house_data.csv in the same folder,
#                then run main.py (IDLE: F5, or terminal: python main.py)
#   NOTE       : All graphs are saved automatically inside a folder called
#                "graphs" (created by the program) with the exact file names
#                given in the questions -> push that folder to GitHub too.
# =====================================================================


# =====================================================================
# IMPORTS  (everything the project needs, with the reason for each)
# =====================================================================
import os                          # to build file paths and create the "graphs" folder
import pandas as pd                # to load the CSV and work with tables (DataFrame)
import numpy as np                 # for maths: np.diff, np.where, np.arange
import matplotlib.pyplot as plt    # to draw and save the graphs


# =====================================================================
# SETTINGS  (change them here only, nowhere else)
# =====================================================================
# __file__ is the location of this main.py. Building every path from it means
# the program always finds the CSV and saves graphs next to main.py,
# no matter from which folder you start it.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "kc_house_data.csv")    # dataset file
GRAPH_FOLDER = os.path.join(BASE_DIR, "graphs")           # folder for saved graphs

# Create the graphs folder. exist_ok=True means "no error if it already exists"
os.makedirs(GRAPH_FOLDER, exist_ok=True)

# Show all columns when printing tables (otherwise pandas hides the middle ones)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)


# =====================================================================
# SCENARIO 1 : Data Loading & Basic Cleaning
# =====================================================================

"""Tasks: 
1. Load the dataset using Pandas. 
2. Display: 
○ First 5 rows 
○ Column names 
3. Check for missing values in: 
○ bedrooms 
○ bathrooms 
○ sqft_living 
○ price 
4. Fill missing values: 
○ bedrooms → use mode 
○ bathrooms → use mean 
○ sqft_living → use mean 
○ price → use mean 
5. Convert these columns to numeric if required: 
○ bedrooms 
○ bathrooms 
○ sqft_living 
○ price"""

print("\n" + "=" * 60)
print("SCENARIO 1 : Data Loading & Basic Cleaning")
print("=" * 60)

# 1. Load the dataset using Pandas
df = pd.read_csv(CSV_FILE)

# 2. Display the first 5 rows and the column names
print("\nFirst 5 rows:")
print(df.head())                          # head() = first 5 rows

print("\nColumn names:")
print(list(df.columns))

# 3. Check for missing values in bedrooms, bathrooms, sqft_living and price
columns_to_check = ["bedrooms", "bathrooms", "sqft_living", "price"]
print("\nMissing values (before):")
print(df[columns_to_check].isnull().sum())   # isnull().sum() counts empty cells per column

# 4. Fill the missing values
# bedrooms -> MODE (most common value). mode() gives a list of the most common
#             values, [0] takes the first one.
df["bedrooms"] = df["bedrooms"].fillna(df["bedrooms"].mode()[0])
# bathrooms, sqft_living and price -> MEAN (average)
df["bathrooms"] = df["bathrooms"].fillna(df["bathrooms"].mean())
df["sqft_living"] = df["sqft_living"].fillna(df["sqft_living"].mean())
df["price"] = df["price"].fillna(df["price"].mean())

# 5. Convert these columns to numeric if required
# to_numeric turns text like "3" into a number. errors="coerce" turns anything
# that is not a number into NaN (empty), which we would then see in the check below.
for col in columns_to_check:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("\nMissing values (after):")
print(df[columns_to_check].isnull().sum())
print("\nData types of these columns:")
print(df[columns_to_check].dtypes)


# =====================================================================
# SCENARIO 2 : Line Graph + Save
# =====================================================================

"""Tasks: 
1. Select: 
○ id 
○ price 
2. Take the first 10 rows only. 
3. Convert price into a NumPy array. 
4. Plot a line graph: 
○ X-axis → index (0–9) 
○ Y-axis → Price 
5. Add: 
○ Title 
○ X-label 
○ Y-label 
6. Save the graph: plt.savefig("house_prices_line.png")"""

print("\n" + "=" * 60)
print("SCENARIO 2 : Prices of the First 10 Houses (Line Graph)")
print("=" * 60)

# 1 & 2. Select id and price, and take the first 10 rows only
first_10 = df[["id", "price"]].head(10)
print(first_10)

# 3. Convert price into a NumPy array
price_first_10 = first_10["price"].to_numpy()

# 4 & 5. Line graph: X = index (0 to 9), Y = price, with title and labels
plt.figure(figsize=(9, 5))
plt.plot(np.arange(10), price_first_10, marker="o", color="darkblue")
plt.title("Prices of the First 10 Houses")
plt.xlabel("House Index (0 - 9)")
plt.ylabel("Price")
plt.xticks(np.arange(10))                          # show 0,1,2,...,9
plt.ticklabel_format(style="plain", axis="y")      # normal numbers, not 1e6
plt.grid(True)
plt.tight_layout()

# 6. Save the graph (before plt.show, otherwise the saved image would be blank)
plt.savefig(os.path.join(GRAPH_FOLDER, "house_prices_line.png"))
plt.show()
plt.close()

print(f"\nCheapest of the 10: {price_first_10.min():,.0f}")
print(f"Costliest of the 10: {price_first_10.max():,.0f}")


# =====================================================================
# SCENARIO 3 : Filtering + Bar Chart + Save
# =====================================================================

"""You want to analyze expensive houses. 
Tasks: 
1. Filter houses where: 
○ price > 1000000 
2. Count number of houses per: 
○ bedrooms 
3. Select top bedroom categories. 
4. Convert results to NumPy arrays. 
5. Plot a bar chart: 
○ X-axis → Bedrooms 
○ Y-axis → Count 
6. Rotate labels if needed. 
7. Save graph: plt.savefig("expensive_houses_bar.png")""" 

print("\n" + "=" * 60)
print("SCENARIO 3 : Expensive Houses by Bedrooms (Bar Chart)")
print("=" * 60)

# 1. Filter houses where price > 1,000,000
expensive = df[df["price"] > 1000000]
print("Expensive houses (price > 1,000,000):", len(expensive))

# 2. Count the number of expensive houses per bedrooms
# value_counts() counts each value and sorts from biggest to smallest
bedroom_counts = expensive["bedrooms"].value_counts()

# 3. Select the top bedroom categories (the first 5 of the sorted list)
top_bedrooms = bedroom_counts.head(5)
print("\nTop 5 bedroom categories:")
print(top_bedrooms)

# 4. Convert the results to NumPy arrays
# The bedroom numbers are changed to text so each one is drawn as its own bar label.
bedroom_labels = top_bedrooms.index.astype(int).astype(str).to_numpy()
bedroom_values = top_bedrooms.to_numpy()

# 5 & 6. Bar chart: X = bedrooms, Y = count (the labels are short numbers,
# so rotation 0 is enough; change rotation if you want to rotate them)
plt.figure(figsize=(8, 5))
plt.bar(bedroom_labels, bedroom_values, color="steelblue")
plt.title("Expensive Houses (Price > 1,000,000) by Bedrooms")
plt.xlabel("Bedrooms")
plt.ylabel("Number of Houses")
plt.xticks(rotation=0)
plt.tight_layout()

# 7. Save the graph
plt.savefig(os.path.join(GRAPH_FOLDER, "expensive_houses_bar.png"))
plt.show()
plt.close()

print(f"\nMost expensive houses have {bedroom_labels[0]} bedrooms "
      f"({bedroom_values[0]} houses).")


# =====================================================================
# SCENARIO 4 : Pie Chart (Bedroom Distribution) + Save
# =====================================================================

"""You want to see the distribution of house types. 
Tasks: 
1. Count number of houses by: 
○ bedrooms 
2. Select top 5 bedroom categories. 
3. Prepare: 
○ Labels 
○ Values 
4. Plot a pie chart. 
5. Add percentage labels. 
6. Save graph: plt.savefig("bedroom_distribution.png")"""

print("\n" + "=" * 60)
print("SCENARIO 4 : Bedroom Distribution (Pie Chart)")
print("=" * 60)

# 1 & 2. Count the houses by bedrooms and select the top 5 categories
top_5_bedrooms = df["bedrooms"].value_counts().head(5)
print(top_5_bedrooms)

# 3. Prepare labels and values
pie_labels = [f"{int(b)} bedrooms" for b in top_5_bedrooms.index]
pie_values = top_5_bedrooms.to_numpy()

# 4 & 5. Pie chart; autopct="%1.1f%%" writes the percentage on every slice
plt.figure(figsize=(7, 7))
plt.pie(pie_values, labels=pie_labels, autopct="%1.1f%%", startangle=90)
plt.title("Top 5 Bedroom Categories")

# 6. Save the graph
plt.savefig(os.path.join(GRAPH_FOLDER, "bedroom_distribution.png"))
plt.show()
plt.close()

print(f"\nMost common house type: {pie_labels[0]}")


# =====================================================================
# SCENARIO 5 : Advanced Analysis + Multiple Graphs
# =====================================================================

"""You want deeper insights from the house dataset. 

Part 1: Feature Creation 
Create a new column: 
Price Category 
● price >= 1000000 → "Luxury" 
● 500000 – 999999 → "Mid Range" 
● < 500000 → "Affordable" 

Part 2: NumPy Usage 
1. Convert price column to a NumPy array. 
2. Calculate price differences using: 
np.diff() 

Part 3: Visualizations 

Line Graph 
Plot price trend for all houses. 

Stacked Bar Chart 
Show count of Price Category per Bedrooms. 

Histogram 
Plot distribution of: 
● price

Part 4: Save All Graphs 
plt.savefig("price_trend.png") 
plt.savefig("price_category_stacked.png") 
plt.savefig("price_histogram.png") 

Part 5: Insights 
Answer these: 
1. Which bedroom category has the most expensive houses? 
2. Which price category is most common? 
3. What is the distribution pattern of house prices? 
○ Right-skewed? 
○ Normal? 
○ Concentrated in a lower price range?"""

print("\n" + "=" * 60)
print("SCENARIO 5 : Advanced Analysis + Multiple Graphs")
print("=" * 60)

# ---------------------------------------------------------------
# PART 1 : Feature Creation - Price Category
# ---------------------------------------------------------------
# price >= 1,000,000 -> Luxury
# 500,000 to 999,999 -> Mid Range
# below 500,000      -> Affordable
# np.where(condition, value_if_true, value_if_false) works on the whole column.
# Two np.where are nested: first check Luxury, otherwise check Mid Range,
# otherwise Affordable.
df["Price Category"] = np.where(df["price"] >= 1000000, "Luxury",
                       np.where(df["price"] >= 500000, "Mid Range", "Affordable"))
print("\nHouses in each price category:")
print(df["Price Category"].value_counts())

# ---------------------------------------------------------------
# PART 2 : NumPy Usage
# ---------------------------------------------------------------
# 1. Convert the price column to a NumPy array
price_array = df["price"].to_numpy()

# 2. np.diff gives (next value - current value): the price change from one row
#    to the next row. The rows are not sorted by date or by price, so these
#    differences only show how much the price jumps between neighbouring rows.
price_diff = np.diff(price_array)
print("\nPrice differences between consecutive houses (np.diff):")
print("  Number of differences :", len(price_diff))
print(f"  Average absolute jump : {np.abs(price_diff).mean():,.0f}")
print(f"  Biggest increase      : {price_diff.max():+,.0f} (row {price_diff.argmax()} -> {price_diff.argmax() + 1})")
print(f"  Biggest decrease      : {price_diff.min():+,.0f} (row {price_diff.argmin()} -> {price_diff.argmin() + 1})")

# ---------------------------------------------------------------
# PART 3 : Visualizations (each one is saved, as asked in Part 4)
# ---------------------------------------------------------------
# ---- Line graph: price trend for all houses ----
plt.figure(figsize=(12, 5))
plt.plot(price_array, linewidth=0.5, color="darkgreen")   # thin line, there are 21,613 points
plt.title("Price Trend of All Houses (in dataset order)")
plt.xlabel("House Index (row number)")
plt.ylabel("Price")
plt.ticklabel_format(style="plain", axis="y")
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "price_trend.png"))
plt.show()
plt.close()

# ---- Stacked bar chart: count of Price Category per Bedrooms ----
# crosstab counts how many houses fall in each (bedrooms, category) pair.
category_counts = pd.crosstab(df["bedrooms"], df["Price Category"])
category_counts = category_counts[["Affordable", "Mid Range", "Luxury"]]   # fixed order

x_positions = np.arange(len(category_counts))          # one position per bedroom value
bottom_values = np.zeros(len(category_counts))         # where the next layer starts

plt.figure(figsize=(11, 6))
for category, color in zip(["Affordable", "Mid Range", "Luxury"],
                           ["tab:green", "tab:blue", "tab:red"]):
    plt.bar(x_positions, category_counts[category].to_numpy(),
            bottom=bottom_values, label=category, color=color)
    bottom_values = bottom_values + category_counts[category].to_numpy()  # next layer on top

plt.title("Price Category per Bedrooms")
plt.xlabel("Bedrooms")
plt.ylabel("Number of Houses")
plt.xticks(x_positions, category_counts.index.to_numpy())
plt.legend()
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "price_category_stacked.png"))
plt.show()
plt.close()

# ---- Histogram: distribution of price ----
plt.figure(figsize=(10, 5))
plt.hist(price_array, bins=50, color="mediumpurple", edgecolor="black")
plt.axvline(price_array.mean(), color="red", linestyle="--", label="Mean")
plt.axvline(np.median(price_array), color="black", linestyle=":", label="Median")
plt.title("Distribution of House Prices")
plt.xlabel("Price")
plt.ylabel("Number of Houses")
plt.ticklabel_format(style="plain", axis="x")
plt.legend()
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "price_histogram.png"))
plt.show()
plt.close()

# ---------------------------------------------------------------
# PART 5 : Insights
# ---------------------------------------------------------------
print("\n" + "-" * 60)
print("INSIGHTS")
print("-" * 60)

# Insight 1: Which bedroom category has the most expensive houses?
# Average price of the houses in every bedroom category, then the highest one.
avg_price_by_bed = df.groupby("bedrooms")["price"].mean()
top_avg_bed = avg_price_by_bed.idxmax()
print("\n1) Which bedroom category has the most expensive houses?")
print(f"   Highest average price: {int(top_avg_bed)} bedrooms ({avg_price_by_bed.max():,.0f})")

# Supporting facts: the bedroom category with the most Luxury houses (it is
# visible in the stacked bar chart) and the single costliest house.
luxury_by_bed = df[df["Price Category"] == "Luxury"]["bedrooms"].value_counts()
print(f"   Most Luxury houses   : {int(luxury_by_bed.index[0])} bedrooms ({luxury_by_bed.iloc[0]} houses)")
top_price_row = df["price"].idxmax()
print(f"   Costliest single house: {df.loc[top_price_row, 'price']:,.0f} "
      f"({int(df.loc[top_price_row, 'bedrooms'])} bedrooms)")

# Insight 2: Which price category is most common?
category_share = df["Price Category"].value_counts()
print("\n2) Which price category is most common?")
for cat, cnt in category_share.items():
    print(f"   {cat}: {cnt} houses ({cnt / len(df) * 100:.1f}%)")
print(f"   -> {category_share.index[0]} is the most common category.")

# Insight 3: What is the distribution pattern of house prices?
# (a) Right-skewed?  mean > median and skewness > 0 means a long tail to the right.
# (b) Normal?        a normal distribution has mean = median and skewness near 0.
# (c) Concentrated in a lower price range?  look at the share of cheaper houses.
mean_price = price_array.mean()
median_price = np.median(price_array)
skewness = df["price"].skew()
below_500k = (price_array < 500000).mean() * 100
below_1m = (price_array < 1000000).mean() * 100
print("\n3) What is the distribution pattern of house prices?")
print(f"   Mean = {mean_price:,.0f}, Median = {median_price:,.0f}, Skewness = {skewness:.2f}")
if mean_price > median_price and skewness > 0:
    print("   Right-skewed?  Yes - a few very expensive houses stretch the tail to the right.")
else:
    print("   Right-skewed?  No.")
if abs(skewness) < 0.5:
    print("   Normal?        Yes - the prices are spread almost evenly around the average.")
else:
    print("   Normal?        No - the prices are not spread evenly around the average.")
if category_share.index[0] == "Affordable":
    print(f"   Concentrated in a lower price range?  Yes - {below_500k:.1f}% of the houses cost less than "
          f"500,000 and {below_1m:.1f}% cost less than 1,000,000.")
else:
    print("   Concentrated in a lower price range?  No.")

# =====================================================================
#   END OF PROJECT - PRICE TAGS & PORCHES
#   All 5 scenarios done. Check the "graphs" folder for the 6 saved images.
# =====================================================================
