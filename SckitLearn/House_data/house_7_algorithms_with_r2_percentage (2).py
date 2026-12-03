# ============================================================
# HOUSE PRICE PREDICTION - 7 MACHINE LEARNING ALGORITHMS
# Dataset: kc_house_data.csv
# Target: price
# ============================================================

# 1. Import required libraries
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# 2. Load dataset
dataset = pd.read_csv("kc_house_data.csv")

print("=" * 70)
print("FIRST 5 ROWS")
print(dataset.head())

print("\nDataset shape:", dataset.shape)
print("\nColumn names:")
print(dataset.columns.tolist())

# 3. Basic data cleaning and feature creation
# Convert date into year and month features
dataset["date"] = pd.to_datetime(dataset["date"], format="%Y%m%dT%H%M%S")
dataset["sale_year"] = dataset["date"].dt.year
dataset["sale_month"] = dataset["date"].dt.month

# Remove ID and original date because they are not useful as raw numeric inputs
dataset = dataset.drop(columns=["id", "date"])

# Remove rows where the target price is missing
dataset = dataset.dropna(subset=["price"])

# 4. Select input features (X) and target (y)
X = dataset.drop(columns=["price"])
y = dataset["price"]

# Treat zipcode as a category rather than a continuous number
categorical_features = ["zipcode"]
numerical_features = [col for col in X.columns if col not in categorical_features]

print("\nShape of X:", X.shape)
print("Shape of y:", y.shape)

# 5. Split dataset into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("\nTraining rows:", len(X_train))
print("Testing rows:", len(X_test))

# 6. Preprocessing
# Numeric columns: fill missing values with median, then scale
# Zipcode: fill missing values with most frequent value, then one-hot encode
numeric_preprocessor = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_preprocessor = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer(transformers=[
    ("numeric", numeric_preprocessor, numerical_features),
    ("categorical", categorical_preprocessor, categorical_features)
])

# 7. Define seven regression algorithms
models = {
    "1. Linear Regression": LinearRegression(),

    "2. Ridge Regression": Ridge(alpha=1.0),

    "3. Lasso Regression": Lasso(alpha=100.0, max_iter=10000),

    "4. Decision Tree Regressor": DecisionTreeRegressor(
        max_depth=15, random_state=42
    ),

    "5. Random Forest Regressor": RandomForestRegressor(
        n_estimators=100, max_depth=20, random_state=42, n_jobs=-1
    ),

    "6. Gradient Boosting Regressor": GradientBoostingRegressor(
        n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42
    ),

    "7. Support Vector Regression": SVR(
        kernel="rbf", C=100, epsilon=0.1
    )
}

# 8. Train, predict, and evaluate all seven models
results = []

for model_name, model in models.items():
    print("\n" + "=" * 70)
    print(model_name)

    # Build a pipeline so preprocessing is fitted only on training data
    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    # Train model
    pipeline.fit(X_train, y_train)

    # Predict house prices
    y_pred = pipeline.predict(X_test)

    # Calculate regression metrics
    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)

    print("Mean Absolute Error (MAE):", round(mae, 2))
    print("Mean Squared Error (MSE):", round(mse, 2))
    print("Root Mean Squared Error (RMSE):", round(rmse, 2))
    print("R2 Score:", round(r2, 4))
    print("R2 Score (%):", round(r2 * 100, 2), "%")

    results.append({
        "Algorithm": model_name,
        "MAE": mae,
        "MSE": mse,
        "RMSE": rmse,
        "R2 Score": r2,
        "R2 Score (%)": r2 * 100
    })

# Note: This is a regression project. R2 Score (%) is not classification accuracy.

# 9. Compare all seven algorithms
results_df = pd.DataFrame(results)
results_df = results_df.sort_values(by="RMSE", ascending=True)

print("\n" + "=" * 70)
print("FINAL COMPARISON OF 7 ALGORITHMS")
print(results_df.to_string(index=False))

# 10. Display the best model based on lowest RMSE
best_model = results_df.iloc[0]

print("\nBest model based on lowest RMSE:")
print(best_model["Algorithm"])
print("RMSE:", round(best_model["RMSE"], 2))
print("R2 Score:", round(best_model["R2 Score"], 4))
print("R2 Score (%):", round(best_model["R2 Score (%)"], 2), "%")

# 11. Save comparison results
results_df.to_csv("housing_algorithm_comparison.csv", index=False)
print("\nResults saved to housing_algorithm_comparison.csv")
