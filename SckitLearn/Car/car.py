# ============================================================
# CAR PRICE PREDICTION - 7 MACHINE LEARNING ALGORITHMS
# Dataset: cardata(1).csv
# Target: Selling_Price
# ============================================================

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


# 1. Load the CSV file
dataset = pd.read_csv("cardata(1).csv")

print("=" * 70)
print("CAR DATASET - FIRST 5 ROWS")
print(dataset.head())

print("\\nDataset shape:", dataset.shape)
print("\\nColumn names:")
print(dataset.columns.tolist())

# 2. Basic data checks
print("\\nMissing values:")
print(dataset.isnull().sum())

# Remove duplicate rows, if any
dataset = dataset.drop_duplicates()

# 3. Feature creation
# Calculate how old the car is using the latest year in the dataset.
current_year = int(dataset["Year"].max())
dataset["Car_Age"] = current_year - dataset["Year"]

# Remove Car_Name and Year:
# Car_Name is a high-cardinality name field; Car_Age is used instead.
dataset = dataset.drop(columns=["Car_Name", "Year"])

# Remove rows where target is missing
dataset = dataset.dropna(subset=["Selling_Price"])

# 4. Split input features and target
X = dataset.drop(columns=["Selling_Price"])
y = dataset["Selling_Price"]

categorical_features = X.select_dtypes(include=["object", "category"]).columns.tolist()
numerical_features = X.select_dtypes(include=np.number).columns.tolist()

print("\\nInput feature shape:", X.shape)
print("Target shape:", y.shape)
print("Categorical features:", categorical_features)
print("Numerical features:", numerical_features)

# 5. Training and testing split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)

print("\\nTraining rows:", len(X_train))
print("Testing rows:", len(X_test))

# 6. Preprocessing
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

# 7. Define exactly seven regression algorithms
models = {
    "1. Linear Regression": LinearRegression(),
    "2. Ridge Regression": Ridge(alpha=1.0),
    "3. Lasso Regression": Lasso(alpha=0.01, max_iter=10000),
    "4. Decision Tree Regressor": DecisionTreeRegressor(
        max_depth=10, random_state=42
    ),
    "5. Random Forest Regressor": RandomForestRegressor(
        n_estimators=200, random_state=42, n_jobs=-1
    ),
    "6. Gradient Boosting Regressor": GradientBoostingRegressor(
        n_estimators=150, learning_rate=0.05, max_depth=3, random_state=42
    ),
    "7. Support Vector Regression": SVR(
        kernel="rbf", C=10, epsilon=0.1
    )
}

# 8. Train, predict, and evaluate all seven models
results = []

for model_name, model in models.items():
    print("\\n" + "=" * 70)
    print(model_name)

    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)

    print("MAE:", round(mae, 4))
    print("MSE:", round(mse, 4))
    print("RMSE:", round(rmse, 4))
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

# 9. Compare all seven algorithms
results_df = pd.DataFrame(results).sort_values(
    by="RMSE", ascending=True
)

print("\\n" + "=" * 70)
print("FINAL COMPARISON OF 7 ALGORITHMS")
print(results_df.to_string(index=False))

# 10. Best model based on lowest RMSE
best_model = results_df.iloc[0]

print("\\nBEST MODEL BASED ON LOWEST RMSE")
print("Algorithm:", best_model["Algorithm"])
print("RMSE:", round(best_model["RMSE"], 4))
print("R2 Score:", round(best_model["R2 Score"], 4))
print("R2 Score (%):", round(best_model["R2 Score (%)"], 2), "%")

# Note: This is a regression problem. R2 Score (%) is not
# classification accuracy. R2 can be negative for poor predictions.

# 11. Save results
results_df.to_csv("car_7_algorithms_comparison.csv", index=False)
print("\\nResults saved to car_7_algorithms_comparison.csv")
