# ======================================================================
# Scottish Hills Dataset
# ======================================================================
import os                                              # work with folders (to create 'graphs')
import pandas as pd                                    # load and clean the table
import numpy as np                                     # NumPy arrays
import matplotlib                                      # plotting library
matplotlib.use("Agg")                                  # draw without opening a window
import matplotlib.pyplot as plt                        # pyplot = plotting functions

# ======================================================================
# SCENARIO 1: Data Loading & Basic Cleaning
# ----------------------------------------------------------------------
'''
 Tasks:
   1. Load the dataset using Pandas.
   2. Display:
        - First 5 rows
        - Column names
   3. Check for missing values in:
        - Height
        - Region
   4. Fill missing values:
        - Height -> use mean
        - Region -> use mode
   5. Convert Height column to numeric if required.
'''
# ======================================================================

df = pd.read_csv("scottish_hills.csv")                 # Task 1: load CSV into a DataFrame

print("First 5 rows:")                                 # heading for the output
print(df.head())                                       # Task 2: head() shows the first 5 rows
print("\nColumn names:")                               # heading for the output
print(df.columns.tolist())                             # Task 2: all column names as a list

print("\nMissing values in every column:")             # heading for the output
print(df.isnull().sum())                               # Task 3: isnull() marks blanks, sum() counts them per column

# NOTE: this file has NO 'Region' column, so check first to avoid a KeyError
if "Region" in df.columns:                             # does the Region column exist?
    print(df[["Height", "Region"]].isnull().sum())     # missing count for Height and Region
else:                                                  # column not present in this dataset
    print("'Region' column not found - Region steps skipped")  # tell the user
    print("Missing in Height:", df["Height"].isnull().sum())   # missing count for Height only

df["Height"] = pd.to_numeric(df["Height"], errors="coerce")    # Task 5: force numeric; bad text becomes NaN
df["Height"] = df["Height"].fillna(df["Height"].mean())        # Task 4: fill missing Height with the MEAN

if "Region" in df.columns:                                     # only if Region exists
    df["Region"] = df["Region"].fillna(df["Region"].mode()[0]) # Task 4: fill with MODE (most common value); [0] = first mode

print("\nMissing after cleaning:")                     # heading for the output
print(df.isnull().sum())                               # confirm there are no missing values left
print("Height dtype:", df["Height"].dtype)             # confirm Height is numeric (float64)

# ======================================================================
# SCENARIO 2: Line Graph + Save
# ----------------------------------------------------------------------
'''
 You want to see how heights vary.
 Tasks:
   1. Select:
        - Hill Name
        - Height
   2. Take first 10 rows only.
   3. Convert Height into a NumPy array.
   4. Plot a line graph:
        - X-axis -> index (0-9)
        - Y-axis -> Height
   5. Add title and labels.
   Save the graph: plt.savefig("hill_heights_line.png")
'''
# ======================================================================

subset = df[["Hill Name", "Height"]]                   # Task 1: keep only these two columns
first10 = subset.head(10)                              # Task 2: first 10 rows only (index 0-9)
print("\nFirst 10 hills:")                             # heading for the output
print(first10)                                         # show the selected rows

heights = first10["Height"].to_numpy()                 # Task 3: convert Height column to a NumPy array
x = np.arange(len(heights))                            # X values: [0, 1, 2, ... 9]

plt.figure(figsize=(8, 5))                             # set the figure size (width, height in inches)
plt.plot(x, heights, marker="o")                       # Task 4: line graph, circle marker on each point
plt.title("Heights of the First 10 Scottish Hills")    # Task 5: title
plt.xlabel("Index (0-9)")                              # Task 5: X-axis label
plt.ylabel("Height (metres)")                          # Task 5: Y-axis label
plt.xticks(x)                                          # show every index 0-9 on the X-axis
plt.grid(True, alpha=0.3)                              # light grid for easier reading

os.makedirs("graphs", exist_ok=True)                   # create 'graphs' folder if missing
plt.savefig("graphs/hill_heights_line.png", dpi=150, bbox_inches="tight")  # save BEFORE show, else image may be blank
plt.close()                                            # close the figure to free memory
print("Graph saved in graphs/hill_heights_line.png")   # confirmation message

# ======================================================================
# NOTE ON 'Region' (needed for Scenarios 3, 4 and 5)
# ----------------------------------------------------------------------
# The CSV has no Region column, so we build one from the Ordnance Survey
# grid reference (Osgrid). Its first 2 letters (NN, NH, NG ...) name the
# 100 km grid square the hill lies in, which acts as a geographic region.
# ======================================================================
if "Region" not in df.columns:                         # only build it if it is missing
    df["Region"] = df["Osgrid"].str[:2]                # first 2 letters of Osgrid = grid square (region)
print("\nRegion column created. Hills per region:")    # heading for the output
print(df["Region"].value_counts())                     # quick look at the new column

# ======================================================================
# SCENARIO 3: Filtering + Bar Chart + Save
# ----------------------------------------------------------------------
'''
 You want to analyze tall hills.
 Tasks:
   1. Filter hills where Height > 900
   2. Count number of hills per Region.
   3. Select top regions.
   4. Convert results to NumPy arrays.
   5. Plot a bar chart:
        - X-axis -> Region
        - Y-axis -> count
   6. Rotate labels for clarity.
   Save graph: plt.savefig("tall_hills_bar.png")
'''
# ======================================================================

tall = df[df["Height"] > 900]                          # Task 1: keep only rows where Height is above 900
region_counts = tall["Region"].value_counts()          # Task 2: count hills per Region (sorted high to low)
top_regions = region_counts.head(5)                    # Task 3: select the top 5 regions
print("\nTop regions for hills above 900:")            # heading for the output
print(top_regions)                                     # show the top regions

labels3 = top_regions.index.to_numpy()                 # Task 4: region names as a NumPy array
counts3 = top_regions.to_numpy()                       # Task 4: counts as a NumPy array

plt.figure(figsize=(8, 5))                             # set the figure size
plt.bar(labels3, counts3, color="seagreen")            # Task 5: bar chart (X = Region, Y = count)
plt.title("Number of Tall Hills (>900 m) per Region")  # chart title
plt.xlabel("Region")                                   # X-axis label
plt.ylabel("Count of Hills")                           # Y-axis label
plt.xticks(rotation=45)                                # Task 6: rotate X labels 45 degrees
plt.savefig("graphs/tall_hills_bar.png", dpi=150, bbox_inches="tight")  # save the graph
plt.close()                                            # close the figure to free memory

# ======================================================================
# SCENARIO 4: Pie Chart (Region Distribution) + Save
# ----------------------------------------------------------------------
'''
 You want to see the distribution of hills.
 Tasks:
   1. Count the number of hills per Region.
   2. Select top 5 regions.
   3. Prepare labels and values.
   4. Plot a pie chart.
   5. Add percentage labels.
   Save graph: plt.savefig("region_distribution.png")
'''
# ======================================================================

all_counts = df["Region"].value_counts()               # Task 1: count hills per Region (all hills)
top5 = all_counts.head(5)                              # Task 2: select the top 5 regions
labels4 = top5.index.to_numpy()                        # Task 3: labels = region names
values4 = top5.to_numpy()                              # Task 3: values = counts

plt.figure(figsize=(7, 7))                             # square figure suits a pie chart
plt.pie(values4, labels=labels4, autopct="%1.1f%%", startangle=90)  # Task 4 & 5: pie with percentage labels (1 decimal)
plt.title("Distribution of Hills by Region (Top 5)")   # chart title
plt.savefig("graphs/region_distribution.png", dpi=150, bbox_inches="tight")  # save the graph
plt.close()                                            # close the figure

# ======================================================================
# SCENARIO 5: Advanced Analysis + Multiple Graphs
# ----------------------------------------------------------------------
'''
 You want deeper insights.
 Part 1: Feature Creation
   1. Create a new column "Height Category":
        - Height >= 1000   -> "Very High"
        - 800 - 999        -> "High"
        - < 800            -> "Moderate"
 Part 2: NumPy Usage
   2. Convert Height column to a NumPy array.
   3. Calculate height differences using np.diff()
 Part 3: Visualizations
   Line Graph        : 4. Plot height trend for all hills.
   Stacked Bar Chart : 5. Count of Height Category per Region.
   Histogram         : 6. Distribution of Height.
 Part 4: Save All Graphs
   plt.savefig("height_trend.png")
   plt.savefig("height_category_stacked.png")
   plt.savefig("height_histogram.png")
 Part 5: Insights
   - Which region has tallest hills
   - Which category is most common
   - Distribution pattern of heights
'''
# ======================================================================

# ---- Part 1: Feature Creation ----
def categorize(h):                                     # function that returns a category for one height
    if h >= 1000:                                      # 1000 m or more
        return "Very High"                             # top category
    elif h >= 800:                                     # 800 to 999.9 m
        return "High"                                  # middle category
    else:                                              # below 800 m
        return "Moderate"                              # lowest category

df["Height Category"] = df["Height"].apply(categorize) # apply the function to every Height value

# ---- Part 2: NumPy Usage ----
height_arr = df["Height"].to_numpy()                   # Height column as a NumPy array
height_diff = np.diff(height_arr)                      # np.diff = each value minus the previous one
print("\nFirst 10 height differences:", height_diff[:10])  # show a few differences
print("Max rise between consecutive hills:", height_diff.max())   # biggest increase
print("Max fall between consecutive hills:", height_diff.min())   # biggest decrease

# ---- Part 3 (a): Line Graph - height trend for all hills ----
plt.figure(figsize=(10, 5))                            # wide figure because there are 282 hills
plt.plot(np.arange(len(height_arr)), height_arr, linewidth=0.8)  # X = hill index, Y = height
plt.title("Height Trend of All Scottish Hills")        # chart title
plt.xlabel("Hill Index")                               # X-axis label
plt.ylabel("Height (metres)")                          # Y-axis label
plt.grid(True, alpha=0.3)                              # light grid
plt.savefig("graphs/height_trend.png", dpi=150, bbox_inches="tight")  # Part 4: save
plt.close()                                            # close the figure

# ---- Part 3 (b): Stacked Bar Chart - category count per region ----
order = ["Moderate", "High", "Very High"]              # fixed stacking order
ct = pd.crosstab(df["Region"], df["Height Category"])  # table: rows = Region, columns = category counts
ct = ct.reindex(columns=order, fill_value=0)           # make sure all 3 categories exist (missing ones = 0)
print("\nCategory count per region:")                  # heading for the output
print(ct)                                              # show the table

ct.plot(kind="bar", stacked=True, figsize=(9, 6))      # stacked bar chart straight from the table
plt.title("Height Category per Region")                # chart title
plt.xlabel("Region")                                   # X-axis label
plt.ylabel("Number of Hills")                          # Y-axis label
plt.xticks(rotation=45)                                # rotate labels
plt.legend(title="Height Category")                    # legend explaining the colors
plt.savefig("graphs/height_category_stacked.png", dpi=150, bbox_inches="tight")  # Part 4: save
plt.close()                                            # close the figure

# ---- Part 3 (c): Histogram - distribution of Height ----
plt.figure(figsize=(8, 5))                             # set the figure size
plt.hist(height_arr, bins=20, color="steelblue", edgecolor="black")  # 20 bins; edges make bars clear
plt.title("Distribution of Hill Heights")              # chart title
plt.xlabel("Height (metres)")                          # X-axis label
plt.ylabel("Frequency (number of hills)")              # Y-axis label
plt.savefig("graphs/height_histogram.png", dpi=150, bbox_inches="tight")  # Part 4: save
plt.close()                                            # close the figure

# ---- Part 5: Insights ----
tallest = df.loc[df["Height"].idxmax()]                # row of the single tallest hill
print("\n--- INSIGHTS ---")                            # heading for the output
print("Tallest hill:", tallest["Hill Name"], "-", tallest["Height"], "m in region", tallest["Region"])  # tallest hill + its region
print("Region with highest average height:", df.groupby("Region")["Height"].mean().idxmax())  # region whose hills are tallest on average
print("Most common category:", df["Height Category"].value_counts().idxmax())  # category with most hills
print("Mean height:", round(df["Height"].mean(), 1), "| Median height:", df["Height"].median())  # compare mean and median
print("Skewness:", round(df["Height"].skew(), 2))      # skew > 0 means a long tail of tall hills (right-skewed)

