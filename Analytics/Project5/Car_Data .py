# =====================================================================
#
#      ___    _    ___  ___
#     / __|  /_\  | _ \/ __|
#    | (__  / _ \ |   /\__ \
#     \___|/_/ \_\|_|_\|___/
#
#   ==============  WHEELS & DEALS  ==============
#
#   PROJECT NAME : WHEELS & DEALS - Decoding Used Car Prices
#   DATASET      : cardata.csv  (301 used cars: Car_Name, Year, Selling_Price,
#                  Present_Price, Kms_Driven, Fuel_Type, Seller_Type,
#                  Transmission, Owner)
#   TOOLS USED   : Pandas (data), NumPy (arrays and maths), Matplotlib (graphs)
#             ______
#          __/__||__\__
#         |  _      _  |
#         '-(_)----(_)-'
#
#   HOW TO RUN : keep this main.py and cardata.csv in the same folder, then
#                run main.py (IDLE: F5, or terminal: python main.py)
#   NOTE       : All graphs are saved in the 'graphs' folder next to main.py
#                (the program creates the folder automatically).
# =====================================================================


# =====================================================================
# IMPORTS  (everything the project needs, with the reason for each)
# =====================================================================
import os                          # to build the file path of the CSV
import pandas as pd                # to load the CSV and work with tables (DataFrame)
import numpy as np                 # for NumPy arrays and maths: np.min, np.max, np.mean
import matplotlib.pyplot as plt

# =====================================================================
# SETTINGS  (change them here only, nowhere else)
# =====================================================================
# __file__ is the location of this main.py. Building the path from it means
# the program always finds cardata.csv, no matter from which folder you start it.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "cardata.csv")        # dataset file
GRAPH_FOLDER = os.path.join(BASE_DIR, "graphs")          # folder where every graph is saved
os.makedirs(GRAPH_FOLDER, exist_ok=True)                 # create the folder if it does not exist yet
SHOW_GRAPHS = False                                      # True = also open each graph in a window (the program waits until you close it)

# Show all columns when printing tables (otherwise pandas hides the middle ones)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)


# =====================================================================
# SCENARIO 1 : Data Loading & Basic Cleaning
# =====================================================================
""" Understand the dataset structure and prepare it for analysis. 
Tasks: 
● Load the dataset using Pandas. 
● Display: 
○ First 5 rows 
○ Last 5 rows 
○ Column names 
○ Shape of dataset 
● Check data types of all columns. 
● Check for missing values in: 
○ Selling_Price 
○ Present_Price 
○ Kms_Driven 
○ Fuel_Type 
● Fill missing values: 
○ Selling_Price → mean 
○ Present_Price → mean 
○ Kms_Driven → mean 
○ Fuel_Type → mode 
● Convert numeric columns to proper numeric type if required: 
○ Selling_Price 
○ Present_Price 
○ Kms_Driven 
○ Year 
● Convert Selling_Price and Kms_Driven into NumPy arrays. 
● Use NumPy to calculate: 
○ minimum selling price 
○ maximum selling price 
○ average selling price"""

print("\n" + "=" * 60)
print("SCENARIO 1 : Data Loading & Basic Cleaning")
print("=" * 60)

# 1. Load the dataset using Pandas
df = pd.read_csv(CSV_FILE)

# 2. Display: first 5 rows, last 5 rows, column names and shape
print("\nFirst 5 rows:")
print(df.head())                          # head() = first 5 rows

print("\nLast 5 rows:")
print(df.tail())                          # tail() = last 5 rows

print("\nColumn names:")
print(list(df.columns))

print("\nShape of dataset (rows, columns):", df.shape)

# 3. Check the data types of all columns
print("\nData types of all columns:")
print(df.dtypes)

# 4. Check for missing values in Selling_Price, Present_Price, Kms_Driven, Fuel_Type
columns_to_check = ["Selling_Price", "Present_Price", "Kms_Driven", "Fuel_Type"]
print("\nMissing values (before):")
print(df[columns_to_check].isnull().sum())    # isnull().sum() counts empty cells per column

# 5. Fill the missing values
# The three number columns are filled with the MEAN (average).
df["Selling_Price"] = df["Selling_Price"].fillna(df["Selling_Price"].mean())
df["Present_Price"] = df["Present_Price"].fillna(df["Present_Price"].mean())
df["Kms_Driven"] = df["Kms_Driven"].fillna(df["Kms_Driven"].mean())

# Fuel_Type is text, so it is filled with the MODE (the most common value).
# mode() gives a list of the most common values, [0] takes the first one.
df["Fuel_Type"] = df["Fuel_Type"].fillna(df["Fuel_Type"].mode()[0])

print("\nMissing values (after):")
print(df[columns_to_check].isnull().sum())

# 6. Convert the numeric columns to the proper numeric type if required
# to_numeric turns text like "3.35" into a number. errors="coerce" turns anything
# that is not a number into NaN (empty), which we would then see in the check below.
numeric_columns = ["Selling_Price", "Present_Price", "Kms_Driven", "Year"]
for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("\nData types of the numeric columns (after conversion):")
print(df[numeric_columns].dtypes)
print("\nMissing values in the numeric columns (after conversion):")
print(df[numeric_columns].isnull().sum())

# 7. Convert Selling_Price and Kms_Driven into NumPy arrays
selling_price = df["Selling_Price"].to_numpy()
kms_driven = df["Kms_Driven"].to_numpy()
print("\nSelling_Price array (first 5 values):", selling_price[:5])
print("Kms_Driven array (first 5 values):   ", kms_driven[:5])

# 8. Use NumPy to calculate the minimum, maximum and average selling price
min_price = np.min(selling_price)         # smallest value
max_price = np.max(selling_price)         # biggest value
avg_price = np.mean(selling_price)        # mean = add everything and divide by how many

print("\nSelling price statistics (calculated with NumPy):")
print("  Minimum selling price :", min_price)
print("  Maximum selling price :", max_price)
print(f"  Average selling price : {avg_price:.2f}")

# ============================================================
# SCENARIO 2: SELLING PRICE TREND (LINE GRAPH)
# ============================================================
"""Tasks: 
● Select: 
        Car_Name 
        Selling_Price 
● Take the first 10 rows only using Pandas. 
● Convert Selling_Price into a NumPy array. 
● Plot a line graph using Matplotlib: 
                           X-axis → row index (0–9)
                           Y-axis → Selling Price 
● Add: 
      title
      x-axis label
      y-axis label
      markers 
● Save the graph with a suitable filename"""

# Select Car_Name and Selling_Price columns and take first 10 rows
car_data = df[["Car_Name", "Selling_Price"]].head(10)

selling_prices = np.array(car_data["Selling_Price"])  # Convert selling prices into NumPy array

row_index = np.arange(len(selling_prices))  # Generate row indexes from 0 to 9

plt.figure(figsize=(10, 6))  # Set the graph size (width=10, height=6)

plt.plot(  # Create a line graph
    row_index,                # X-axis: Row index
    selling_prices,           # Y-axis: Selling price
    marker="o",               # Display circular markers at data points
    linestyle="-",            # Connect points using a solid line
    linewidth=2,              # Set line thickness
    markersize=7,             # Set marker size
    label="Selling Price"     # Set legend label
)

plt.title("Selling Price Trend of First 10 Cars", fontsize=14, fontweight="bold")  # Add graph title
plt.xlabel("Row Index", fontsize=12)  # Add X-axis label
plt.ylabel("Selling Price (in Lakhs)", fontsize=12)  # Add Y-axis label

plt.grid(True, linestyle="--", alpha=0.6)  # Display grid lines
plt.legend()  # Display graph legend

plt.tight_layout()  # Adjust graph spacing
plt.savefig(os.path.join(GRAPH_FOLDER, "scenario2_selling_price_trend.png"), dpi=300, bbox_inches="tight")  # Save line graph
if SHOW_GRAPHS:
    plt.show()  # Display line graph (only if SHOW_GRAPHS = True)
plt.close()  # close the figure to free memory


# ============================================================
# SCENARIO 3: EXPENSIVE CARS ANALYSIS (BAR CHART)
# ============================================================
"""Tasks:
● Filter cars where: 
      Selling_Price > 10 
● Group the filtered data by: 
      Fuel_Type 
● Count number of cars in each fuel type. 
● Convert: 
       fuel type labels 
       counts 
into NumPy arrays. 
● Plot a bar chart using Matplotlib: 
          X-axis → Fuel Type 
          Y-axis → Count of expensive cars 
● Add: 
        title 
        x-label 
        y-label 
● Save the graph."""

expensive_cars = df[df["Selling_Price"] > 10]  # Filter cars with selling price greater than 10

fuel_counts = expensive_cars.groupby("Fuel_Type").size()  # Group by fuel type and count cars

fuel_types = np.array(fuel_counts.index)  # Convert fuel type labels into NumPy array
car_counts = np.array(fuel_counts.values)  # Convert car counts into NumPy array

plt.figure(figsize=(9, 6))  # Set the bar chart size

plt.bar(  # Create a bar chart
    fuel_types,                         # X-axis: Fuel types
    car_counts,                         # Y-axis: Number of expensive cars
    width=0.5,                          # Set bar width
    label="Number of Expensive Cars"    # Set legend label
)

plt.title("Fuel Type Distribution Among Expensive Cars", fontsize=14, fontweight="bold")  # Add graph title
plt.xlabel("Fuel Type", fontsize=12)  # Add X-axis label
plt.ylabel("Number of Expensive Cars", fontsize=12)  # Add Y-axis label

plt.grid(axis="y", linestyle="--", alpha=0.6)  # Display horizontal grid lines
plt.legend()  # Display graph legend

plt.tight_layout()  # Adjust graph spacing
plt.savefig(os.path.join(GRAPH_FOLDER, "scenario3_expensive_cars_analysis.png"), dpi=300, bbox_inches="tight")  # Save bar chart
if SHOW_GRAPHS:
    plt.show()  # Display bar chart (only if SHOW_GRAPHS = True)
plt.close()  # close the figure to free memory


# ============================================================
# FINAL STATUS
# ============================================================

print("Scenario 2 graph saved successfully!")  # Confirm Scenario 2 completion
print("Scenario 3 graph saved successfully!")  # Confirm Scenario 3 completion
print("Both scenarios completed successfully!")  # Confirm both scenarios completed

# ==========================================================
# SCENARIO 4: Fuel Type Distribution (Pie Chart)
# ==========================================================
"""Understand the overall distribution of cars by fuel type. 
Tasks: 
● Count the number of cars in each: 
○ Fuel_Type 
● Select all categories or top categories if needed. 
● Prepare: 
○ labels 
○ values 
● Convert values into a NumPy array. 
● Plot a pie chart using Matplotlib. 
● Add: 
○ percentage labels 
○ title 
● Save the graph."""

fuel_counts = df["Fuel_Type"].value_counts()           # count of cars per fuel type (sorted high to low)
print("Fuel type counts:\n", fuel_counts)              # show the counts in the console

labels = fuel_counts.index.to_numpy()                  # category names (Petrol, Diesel, CNG) as NumPy array
values = fuel_counts.values                            # counts as NumPy array (only 3 categories, so we keep all)

plt.figure(figsize=(6, 6))                             # square figure so the pie is circular
plt.pie(values, labels=labels,                         # draw pie: slice size = count
        autopct="%1.1f%%",                             # show percentage on each slice
        startangle=90)                                 # start first slice at top for readability
plt.title("Fuel Type Distribution of Cars")            # chart title
plt.savefig(os.path.join(GRAPH_FOLDER, "fuel_type_distribution.png"), dpi=150, bbox_inches="tight")  # save the graph
plt.close()                                            # close figure to free memory

# Interpretation
top_fuel = labels[0]                                   # first label = most common fuel type
print(f"Most common fuel type: {top_fuel} "
      f"({values[0] / values.sum() * 100:.1f}% of cars)")   # print its share

# =============================================================
# SCENARIO 5: Present Price vs Selling Price (Scatter Plot)
# =============================================================
"""Check whether cars with higher present price also have higher selling price. 
Tasks: 
● Select: 
○ Present_Price 
○ Selling_Price 
● Remove missing values if any. 
● Take a smaller sample (for example first 50 or 100 rows) using Pandas. 
● Convert both columns into NumPy arrays. 
● Plot a scatter plot using Matplotlib: 
○ X-axis → Present_Price 
○ Y-axis → Selling_Price 
● Add: 
○ title 
○ x-label 
○ y-label 
● Observe whether there is a positive relationship. 
● Save the graph."""

price_df = df[["Present_Price", "Selling_Price"]]      # select only the two required columns
price_df = price_df.dropna()                           # remove rows with missing values (none here, but safe)
sample = price_df.head(100)                            # take the first 100 rows as a smaller sample

x = sample["Present_Price"].to_numpy()                 # X values as NumPy array
y = sample["Selling_Price"].to_numpy()                 # Y values as NumPy array

plt.figure(figsize=(8, 5))                             # figure size
plt.scatter(x, y, color="teal", alpha=0.7)             # scatter plot; alpha helps see overlapping points
plt.title("Present Price vs Selling Price")            # chart title
plt.xlabel("Present Price (lakhs)")                    # x-axis label
plt.ylabel("Selling Price (lakhs)")                    # y-axis label
plt.grid(alpha=0.3)                                    # light grid for easy reading
plt.savefig(os.path.join(GRAPH_FOLDER, "present_vs_selling_price.png"), dpi=150, bbox_inches="tight")  # save the graph
plt.close()

corr = np.corrcoef(x, y)[0, 1]                         # correlation coefficient (-1 to +1) using NumPy
print(f"Correlation between Present and Selling price: {corr:.2f}")  # close to +1 = strong positive link
if corr > 0:                                           # decide the observation automatically
    print("Observation: Positive relationship - cars with higher present price "
          "tend to have a higher selling price.")
else:
    print("Observation: No positive relationship found.")
# ====================================================================
#  SCENARIO 6 : CAR AGE CATEGORY + BAR CHART
# ====================================================================
""" Create a new feature using year and compare car categories. 
Tasks: 
● Create a new column using Pandas: 
Car Age Category 
● Year >= 2015 → "New" 
● 2010 to 2014 → "Medium" 
● < 2010 → "Old" 
● Count number of cars in each: 
○ Car Age Category 
● Convert category names and counts into NumPy arrays. 
● Plot a bar chart using Matplotlib: 
○ X-axis → Car Age Category 
○ Y-axis → Count 
● Add title and labels. 
● Save the graph."""

def age_category(year):                               # function that labels one car by its year
    if year >= 2015:                                  # 2015 or later
        return "New"
    elif year >= 2010:                                # 2010 to 2014
        return "Medium"
    else:                                             # before 2010
        return "Old"

df["Car Age Category"] = df["Year"].apply(age_category)   # create new column using the function
counts = df["Car Age Category"].value_counts()            # number of cars in each category
counts = counts.reindex(["New", "Medium", "Old"])         # fix a logical order of bars
labels = counts.index.to_numpy()                          # category names -> NumPy array
values = counts.values                                    # counts -> NumPy array

plt.figure(figsize=(7, 5))
bars = plt.bar(labels, values, color=["green", "orange", "red"])  # bar chart, one color per bar
plt.bar_label(bars)                                       # print the count on top of each bar
plt.title("Number of Cars by Age Category")
plt.xlabel("Car Age Category")
plt.ylabel("Count")
plt.savefig(os.path.join(GRAPH_FOLDER, "car_age_category_bar.png"), dpi=150, bbox_inches="tight")
plt.close()
print("S6:\n", counts.to_string())
      
# ====================================================================
# SCENARIO 7 : KMS DRIVEN HISTOGRAM
# ====================================================================
"""Understand how the cars are distributed based on kilometers driven. 
Tasks: 
● Select: 
○ Kms_Driven 
● Convert it into a NumPy array. 
● Plot a histogram using Matplotlib: 
○ X-axis → Kms Driven 
○ Y-axis → Frequency 
● Choose suitable number of bins. 
● Add: 
○ title 
○ x-label 
○ y-label 
● Save the graph.
● Observe whether most cars have lower or higher mileage."""

kms = df["Kms_Driven"].to_numpy()                     # Kms_Driven -> NumPy array

plt.figure(figsize=(8, 5))
plt.hist(kms, bins=20, color="skyblue", edgecolor="black")  # 20 bins = 20 ranges of kms
plt.title("Distribution of Kms Driven")
plt.xlabel("Kms Driven")
plt.ylabel("Frequency (number of cars)")
plt.savefig(os.path.join(GRAPH_FOLDER, "kms_driven_histogram.png"), dpi=150, bbox_inches="tight")
plt.close()

median_kms = np.median(kms)                           # middle value of mileage
mean_kms = np.mean(kms)                               # average mileage
print(f"S7: median = {median_kms:.0f}, mean = {mean_kms:.0f}")
print("Most cars have", "LOWER" if median_kms < 50000 else "HIGHER", "mileage")  # observation

# =====================================================================
# SCENARIO 8 : Transmission-wise Selling Price Comparison
# =====================================================================
"""Compare average selling price for manual vs automatic cars. 
Tasks: 
● Group data by: 
○ Transmission 
● Calculate: 
○ average Selling_Price 
● Convert transmission labels and average prices into NumPy arrays. 
● Plot a bar chart using Matplotlib: 
○ X-axis → Transmission 
○ Y-axis → Average Selling Price 
● Add title and labels. 
● Save the graph."""

print("\n" + "=" * 60)
print("SCENARIO 8 : Transmission-wise Selling Price Comparison")
print("=" * 60)

# 1 & 2. Group the data by Transmission and calculate the average Selling_Price
# groupby("Transmission") puts all Manual cars in one pile and all Automatic
# cars in another pile. ["Selling_Price"].mean() then averages each pile.
average_price = df.groupby("Transmission")["Selling_Price"].mean()
print("\nAverage selling price for each transmission:")
print(average_price)

# For a fair reading, also see how many cars are in each pile
print("\nNumber of cars in each transmission group:")
print(df["Transmission"].value_counts())

# 3. Convert the transmission labels and the average prices into NumPy arrays
transmission_labels = average_price.index.to_numpy()      # ['Automatic' 'Manual']
average_prices = average_price.to_numpy()                 # their average prices

# 4 & 5. Bar chart: X-axis = Transmission, Y-axis = Average Selling Price
# with a title and axis labels
plt.figure(figsize=(7, 5))
plt.bar(transmission_labels, average_prices, color=["tab:blue", "tab:orange"])
plt.title("Average Selling Price by Transmission")
plt.xlabel("Transmission")
plt.ylabel("Average Selling Price")

# Write the value on top of every bar so the graph is easy to read
for position, value in zip(np.arange(len(average_prices)), average_prices):
    plt.text(position, value, f"{value:.2f}", ha="center", va="bottom")

plt.tight_layout()

# 6. Save the graph (before plt.show, otherwise the saved image would be blank)
plt.savefig(os.path.join(GRAPH_FOLDER, "transmission_avg_price_bar.png"))
if SHOW_GRAPHS:
    plt.show()
plt.close()

# Which transmission has the higher average selling price?
higher = average_price.idxmax()           # idxmax gives the name of the biggest value
lower = average_price.idxmin()
print(f"\n{higher} cars have the higher average selling price "
      f"({average_price[higher]:.2f} against {average_price[lower]:.2f} for {lower} cars).")


# =====================================================================
# SCENARIO 9 : Seller Type Analysis
# =====================================================================
""" Compare how many cars are sold by dealers and individuals. 
Tasks: 
● Count number of cars by: 
○ Seller_Type 
● Convert results into NumPy arrays. 
● Plot a bar chart or pie chart using Matplotlib. 
● Add labels and title. 
● Save the graph. 
● Identify which seller type is more common."""

print("\n" + "=" * 60)
print("SCENARIO 9 : Seller Type Analysis")
print("=" * 60)

# 1. Count the number of cars by Seller_Type
# value_counts() counts how many times each seller type appears, biggest first
seller_counts = df["Seller_Type"].value_counts()
print("\nNumber of cars sold by each seller type:")
print(seller_counts)

# 2. Convert the results into NumPy arrays
seller_labels = seller_counts.index.to_numpy()            # ['Dealer' 'Individual']
seller_values = seller_counts.to_numpy()                  # their counts

# 3 & 4. Bar chart with labels and title
plt.figure(figsize=(7, 5))
plt.bar(seller_labels, seller_values, color=["tab:green", "tab:red"])
plt.title("Number of Cars Sold by Seller Type")
plt.xlabel("Seller Type")
plt.ylabel("Number of Cars")

# Write the count on top of every bar
for position, value in zip(np.arange(len(seller_values)), seller_values):
    plt.text(position, value, str(value), ha="center", va="bottom")

plt.tight_layout()

# 5. Save the graph
plt.savefig(os.path.join(GRAPH_FOLDER, "seller_type_bar.png"))
if SHOW_GRAPHS:
    plt.show()
plt.close()

# 6. Identify which seller type is more common
more_common = seller_labels[0]            # the first one after value_counts() is the biggest
share = seller_values[0] / seller_values.sum() * 100
print(f"\n{more_common} is the more common seller type: {seller_values[0]} of "
      f"{seller_values.sum()} cars ({share:.1f}%).")

# =====================================================================
#  SCENARIO 10 : ADVANCED ANALYSIS
# =====================================================================
""" Perform deeper analysis using Pandas, NumPy, and Matplotlib.

Part 1: Feature Creation 
Create a new column: 
Price Difference 
● Price Difference = Present_Price - Selling_Price 
This shows how much value the car has depreciated. 

Part 2: NumPy Usage 
● Convert Selling_Price into a NumPy array. 
● Use NumPy to calculate price changes between consecutive rows using: 
○ np.diff() 
● Convert Price Difference column into a NumPy array. 
● Find: 
○ average depreciation 
○ maximum depreciation 
○ minimum depreciation 

Part 3: Visualizations 

Line Graph 
● Plot Selling_Price trend for all cars. 

Bar Chart 
● Show average Selling_Price by Fuel_Type. 

Histogram 
● Plot distribution of Selling_Price.

Part 4: Insights 
Answer these: 
● Which fuel type has the highest average selling price? 
● Which transmission type has higher average selling price? 
● Are most cars concentrated in lower selling prices or higher selling prices? 
● Do older cars tend to have lower selling prices?"""


# ======================= PART 1 : FEATURE CREATION =======================
df["Price Difference"] = df["Present_Price"] - df["Selling_Price"]  # calculate depreciation

print("PART 1: Price Difference (first 5 cars):")
print(df[["Car_Name", "Present_Price", "Selling_Price", "Price Difference"]].head().to_string(index=False))

# ======================= PART 2 : NUMPY USAGE =======================
selling_prices = df["Selling_Price"].dropna().to_numpy()  # Selling_Price -> NumPy array

price_changes = np.diff(selling_prices)                  # difference between consecutive CSV rows
price_difference = df["Price Difference"].dropna().to_numpy()  # Price Difference -> NumPy array

average_depreciation = np.mean(price_difference)         # calculate average depreciation
maximum_depreciation = np.max(price_difference)          # find maximum depreciation
minimum_depreciation = np.min(price_difference)          # find minimum depreciation

print("\nPART 2: NumPy Results")
print("Selling_Price array (first 10):", selling_prices[:10])
print("Price changes between consecutive rows (first 10):", price_changes[:10])
print(f"Average depreciation: {average_depreciation:.2f} lakhs")
print(f"Maximum depreciation: {maximum_depreciation:.2f} lakhs")
print(f"Minimum depreciation: {minimum_depreciation:.2f} lakhs")

# ======================= PART 3 : VISUALIZATIONS =======================

# ----------------------- LINE GRAPH : SELLING PRICE TREND -----------------------
plt.figure(figsize=(9, 5))
plt.plot(range(1, len(selling_prices) + 1), selling_prices, color="blue", linewidth=1.5)
plt.title("Selling Price Trend for All Cars")
plt.xlabel("Car Row Number")
plt.ylabel("Selling Price (lakhs)")
plt.grid(True, linestyle="--", alpha=0.4)
plt.savefig(os.path.join(GRAPH_FOLDER, "selling_price_line_graph.png"), dpi=150, bbox_inches="tight")
plt.close()

# ----------------------- BAR CHART : AVERAGE SELLING PRICE BY FUEL TYPE -----------------------
fuel_average = df.groupby("Fuel_Type")["Selling_Price"].mean().sort_values(ascending=False)
fuel_labels = fuel_average.index.to_numpy()             # fuel types -> NumPy array
fuel_values = fuel_average.values                        # average prices -> NumPy array

plt.figure(figsize=(8, 5))
bars = plt.bar(fuel_labels, fuel_values, color=["teal", "orange", "purple"][:len(fuel_labels)])
plt.bar_label(bars, fmt="%.2f")
plt.title("Average Selling Price by Fuel Type")
plt.xlabel("Fuel Type")
plt.ylabel("Average Selling Price (lakhs)")
plt.grid(axis="y", linestyle="--", alpha=0.4)
plt.savefig(os.path.join(GRAPH_FOLDER, "average_selling_price_by_fuel.png"), dpi=150, bbox_inches="tight")
plt.close()

# ----------------------- HISTOGRAM : SELLING PRICE DISTRIBUTION -----------------------
plt.figure(figsize=(8, 5))
plt.hist(selling_prices, bins=20, color="skyblue", edgecolor="black")
plt.title("Distribution of Selling Prices")
plt.xlabel("Selling Price (lakhs)")
plt.ylabel("Number of Cars")
plt.grid(axis="y", linestyle="--", alpha=0.4)
plt.savefig(os.path.join(GRAPH_FOLDER, "selling_price_histogram.png"), dpi=150, bbox_inches="tight")
plt.close()

# ======================= PART 4 : INSIGHTS =======================

# Question 1: Which fuel type has the highest average selling price?
highest_fuel = fuel_average.idxmax()
highest_fuel_price = fuel_average.max()

# Question 2: Which transmission type has higher average selling price?
transmission_average = df.groupby("Transmission")["Selling_Price"].mean().sort_values(ascending=False)
highest_transmission = transmission_average.idxmax()
highest_transmission_price = transmission_average.max()

# Question 3: Are most cars concentrated in lower or higher selling prices?
median_price = np.median(selling_prices)
mean_price = np.mean(selling_prices)
lower_price_count = np.sum(selling_prices <= 5)          # cars priced at 5 lakhs or below
higher_price_count = np.sum(selling_prices > 5)           # cars priced above 5 lakhs

# Question 4: Do older cars tend to have lower selling prices?
year_price_correlation = df[["Year", "Selling_Price"]].corr().iloc[0, 1]
average_price_by_year = df.groupby("Year")["Selling_Price"].mean()
oldest_year = average_price_by_year.index.min()
newest_year = average_price_by_year.index.max()
oldest_year_price = average_price_by_year.loc[oldest_year]
newest_year_price = average_price_by_year.loc[newest_year]

print("\nPART 3: Graphs saved in the 'graphs' folder:")
print("1. selling_price_line_graph.png")
print("2. average_selling_price_by_fuel.png")
print("3. selling_price_histogram.png")

print("\nPART 4: INSIGHTS")
print(f"Q1. Highest average selling price by fuel type: {highest_fuel} ({highest_fuel_price:.2f} lakhs)")
print("\nAverage selling price by fuel type:")
print(fuel_average.round(2).to_string())

print(f"\nQ2. Transmission with higher average selling price: {highest_transmission} ({highest_transmission_price:.2f} lakhs)")
print("\nAverage selling price by transmission:")
print(transmission_average.round(2).to_string())

print(f"\nQ3. Average selling price: {mean_price:.2f} lakhs")
print(f"Median selling price: {median_price:.2f} lakhs")
print(f"Cars priced at 5 lakhs or below: {lower_price_count}")
print(f"Cars priced above 5 lakhs: {higher_price_count}")
print("Insight:", "Most cars are concentrated in LOWER selling prices." if lower_price_count > higher_price_count else "Most cars are concentrated in HIGHER selling prices.")

print(f"\nQ4. Correlation between Year and Selling_Price: {year_price_correlation:.2f}")
print(f"Average price in oldest model year ({oldest_year}): {oldest_year_price:.2f} lakhs")
print(f"Average price in newest model year ({newest_year}): {newest_year_price:.2f} lakhs")
if year_price_correlation > 0:
    print("Insight: Newer cars generally tend to have higher selling prices, so older cars tend to sell for less.")
elif year_price_correlation < 0:
    print("Insight: The dataset shows a negative relationship; newer model years tend to have lower selling prices.")
else:
    print("Insight: There is little or no linear relationship between car year and selling price.")

print("\nScenario 10 completed successfully.")






