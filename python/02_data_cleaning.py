import os
import pandas as pd
import numpy as np

# -------------------------------------------------
# 1. File paths
# -------------------------------------------------

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

INPUT_PATH = os.path.join(
    BASE_DIR,
    "data",
    "MasterFood_Beverage_Data.csv"
)

CLEANED_PATH = os.path.join(
    BASE_DIR,
    "data",
    "cleaned_masterfood_beverage_data.csv"
)

ANOMALY_PATH = os.path.join(
    BASE_DIR,
    "report",
    "data_quality_anomalies.csv"
)

SUMMARY_PATH = os.path.join(
    BASE_DIR,
    "report",
    "data_quality_summary.csv"
)


# -------------------------------------------------
# 2. Load dataset
# -------------------------------------------------

df = pd.read_csv(INPUT_PATH)

original_rows = len(df)
original_columns = len(df.columns)


# -------------------------------------------------
# 3. Standardize column names
# -------------------------------------------------

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(
        " ",
        "_"
    )
)


# -------------------------------------------------
# 4. Clean text columns
# -------------------------------------------------

text_columns = [
    "transaction_id",
    "product_id",
    "product_name",
    "category",
    "supplier",
    "store_location",
    "storage_condition",
    "promotion_flag",
    "weather_condition",
    "season",
    "wastage_reason"
]

for column in text_columns:

    if column in df.columns:

        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )


# -------------------------------------------------
# 5. Convert date columns
# -------------------------------------------------

date_columns = [
    "date",
    "manufacture_date",
    "expiry_date"
]

for column in date_columns:

    df[column] = pd.to_datetime(
        df[column],
        errors="coerce"
    )


# -------------------------------------------------
# 6. Convert numeric columns
# -------------------------------------------------

numeric_columns = [
    "opening_stock_qty",
    "received_qty",
    "closing_stock_qty",
    "reorder_level",
    "lead_time_days",
    "shelf_life_days",
    "days_to_expiry",
    "storage_temperature_c",
    "demand_forecast_qty",
    "actual_demand_qty",
    "customer_footfall",
    "wastage_qty",
    "unit_cost_price",
    "unit_selling_price",
    "discount_percent",
    "sales_revenue",
    "waste_cost",
    "profit_margin"
]

for column in numeric_columns:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )


# -------------------------------------------------
# 7. Missing value handling
# -------------------------------------------------

missing_values_before = int(
    df.isnull().sum().sum()
)


# Numeric missing values → median
for column in numeric_columns:

    if df[column].isnull().any():

        median_value = df[column].median()

        df[column] = df[column].fillna(
            median_value
        )


# Text missing values → mode
for column in text_columns:

    if df[column].isnull().any():

        mode_value = df[column].mode()

        if not mode_value.empty:

            df[column] = df[column].fillna(
                mode_value.iloc[0]
            )

        else:

            df[column] = df[column].fillna(
                "Unknown"
            )


# Remove rows with critical missing values
critical_columns = [
    "transaction_id",
    "date",
    "product_id",
    "product_name"
]

critical_missing_rows = int(
    df[critical_columns]
    .isnull()
    .any(axis=1)
    .sum()
)

df = df.dropna(
    subset=critical_columns
).copy()


# -------------------------------------------------
# 8. Remove exact duplicates
# -------------------------------------------------

duplicate_count = int(
    df.duplicated().sum()
)

df = df.drop_duplicates().copy()


# -------------------------------------------------
# 9. Business-rule validation
# -------------------------------------------------

df["invalid_manufacture_expiry"] = (
    df["expiry_date"]
    < df["manufacture_date"]
)

df["invalid_transaction_expiry"] = (
    df["expiry_date"]
    < df["date"]
)


quantity_columns = [
    "opening_stock_qty",
    "received_qty",
    "closing_stock_qty",
    "reorder_level",
    "lead_time_days",
    "shelf_life_days",
    "days_to_expiry",
    "demand_forecast_qty",
    "actual_demand_qty",
    "customer_footfall",
    "wastage_qty"
]

for column in quantity_columns:

    df[f"invalid_{column}"] = (
        df[column] < 0
    )


df["invalid_discount_percent"] = ~(
    df["discount_percent"]
    .between(
        0,
        100
    )
)


# -------------------------------------------------
# 10. Feature engineering
# -------------------------------------------------

df["available_stock_qty"] = (
    df["opening_stock_qty"]
    + df["received_qty"]
)


df["expected_closing_stock_qty"] = (
    df["available_stock_qty"]
    - df["actual_demand_qty"]
    - df["wastage_qty"]
)


df["inventory_balance_difference"] = (
    df["closing_stock_qty"]
    - df["expected_closing_stock_qty"]
)


df["inventory_balance_mismatch"] = (
    df["inventory_balance_difference"]
    .abs()
    > 1
)


df["wastage_percent"] = np.where(

    df["available_stock_qty"] > 0,

    (
        df["wastage_qty"]
        / df["available_stock_qty"]
    ) * 100,

    0
)


df["forecast_error"] = (
    df["actual_demand_qty"]
    - df["demand_forecast_qty"]
)


df["absolute_forecast_error"] = (
    df["forecast_error"].abs()
)


df["forecast_accuracy_percent"] = np.where(

    df["actual_demand_qty"] > 0,

    100 - (
        df["absolute_forecast_error"]
        / df["actual_demand_qty"]
        * 100
    ),

    0
)


df["forecast_accuracy_percent"] = (
    df["forecast_accuracy_percent"]
    .clip(
        lower=0,
        upper=100
    )
)


df["stock_status"] = np.where(

    df["closing_stock_qty"]
    <= df["reorder_level"],

    "Reorder Required",

    "Sufficient Stock"
)


df["expiry_risk"] = np.select(

    [
        df["days_to_expiry"] <= 3,
        df["days_to_expiry"] <= 7
    ],

    [
        "High Risk",
        "Medium Risk"
    ],

    default="Low Risk"
)


# -------------------------------------------------
# 11. Formula validation
# -------------------------------------------------

df["calculated_sales_revenue"] = (

    df["actual_demand_qty"]

    * df["unit_selling_price"]

    * (
        1
        - df["discount_percent"] / 100
    )
)


df["revenue_difference"] = (

    df["sales_revenue"]

    - df["calculated_sales_revenue"]

).abs()


df["revenue_formula_mismatch"] = (
    df["revenue_difference"] > 1
)


df["calculated_waste_cost"] = (

    df["wastage_qty"]

    * df["unit_cost_price"]
)


df["waste_cost_difference"] = (

    df["waste_cost"]

    - df["calculated_waste_cost"]

).abs()


df["waste_cost_formula_mismatch"] = (
    df["waste_cost_difference"] > 1
)


# -------------------------------------------------
# 12. IQR anomaly detection
# -------------------------------------------------

iqr_columns = [
    "opening_stock_qty",
    "received_qty",
    "closing_stock_qty",
    "lead_time_days",
    "days_to_expiry",
    "storage_temperature_c",
    "demand_forecast_qty",
    "actual_demand_qty",
    "customer_footfall",
    "wastage_qty",
    "sales_revenue",
    "waste_cost",
    "profit_margin"
]


outlier_columns = []


for column in iqr_columns:

    q1 = df[column].quantile(0.25)

    q3 = df[column].quantile(0.75)

    iqr = q3 - q1

    lower_bound = (
        q1
        - 1.5 * iqr
    )

    upper_bound = (
        q3
        + 1.5 * iqr
    )

    outlier_column = (
        f"{column}_outlier"
    )

    df[outlier_column] = (

        (df[column] < lower_bound)

        |

        (df[column] > upper_bound)
    )

    outlier_columns.append(
        outlier_column
    )


# -------------------------------------------------
# 13. Overall quality flag
# -------------------------------------------------

quality_flag_columns = [
    "invalid_manufacture_expiry",
    "invalid_transaction_expiry",
    "invalid_discount_percent",
    "inventory_balance_mismatch",
    "revenue_formula_mismatch",
    "waste_cost_formula_mismatch"
]


for column in quantity_columns:

    quality_flag_columns.append(
        f"invalid_{column}"
    )


quality_flag_columns = (
    quality_flag_columns
    + outlier_columns
)


df["flagged_for_review"] = (

    df[quality_flag_columns]
    .any(axis=1)
)


# -------------------------------------------------
# 14. Save anomaly report
# -------------------------------------------------

anomaly_df = df[
    df["flagged_for_review"]
].copy()


anomaly_df.to_csv(
    ANOMALY_PATH,
    index=False
)


# -------------------------------------------------
# 15. Remove only critically invalid records
# -------------------------------------------------

critical_invalid = (

    df["invalid_manufacture_expiry"]

    |

    df["invalid_transaction_expiry"]

    |

    df["invalid_discount_percent"]
)


for column in quantity_columns:

    critical_invalid = (

        critical_invalid

        |

        df[f"invalid_{column}"]
    )


cleaned_df = df[
    ~critical_invalid
].copy()


# -------------------------------------------------
# 16. Save cleaned dataset
# -------------------------------------------------

cleaned_df.to_csv(
    CLEANED_PATH,
    index=False
)


# -------------------------------------------------
# 17. Create cleaning summary
# -------------------------------------------------

summary_data = {

    "metric": [

        "Original Rows",

        "Original Columns",

        "Missing Values Before Handling",

        "Duplicate Rows Removed",

        "Critical Missing Rows Removed",

        "Invalid Manufacture Expiry",

        "Invalid Transaction Expiry",

        "Inventory Balance Mismatches",

        "Revenue Formula Mismatches",

        "Waste Cost Formula Mismatches",

        "Rows Flagged For Review",

        "Cleaned Rows"
    ],

    "value": [

        original_rows,

        original_columns,

        missing_values_before,

        duplicate_count,

        critical_missing_rows,

        int(
            df[
                "invalid_manufacture_expiry"
            ].sum()
        ),

        int(
            df[
                "invalid_transaction_expiry"
            ].sum()
        ),

        int(
            df[
                "inventory_balance_mismatch"
            ].sum()
        ),

        int(
            df[
                "revenue_formula_mismatch"
            ].sum()
        ),

        int(
            df[
                "waste_cost_formula_mismatch"
            ].sum()
        ),

        int(
            df[
                "flagged_for_review"
            ].sum()
        ),

        len(cleaned_df)
    ]
}


summary_df = pd.DataFrame(
    summary_data
)


summary_df.to_csv(
    SUMMARY_PATH,
    index=False
)


print(
    "\n========== DATA CLEANING SUMMARY =========="
)

print(
    summary_df.to_string(
        index=False
    )
)

print(
    "\nCleaned dataset saved to:"
)

print(CLEANED_PATH)

print(
    "\nAnomaly report saved to:"
)

print(ANOMALY_PATH)

print(
    "\nQuality summary saved to:"
)

print(SUMMARY_PATH)

print(
    "\nData cleaning and quality validation completed."
)