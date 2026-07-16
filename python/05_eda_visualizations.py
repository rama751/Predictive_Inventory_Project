import os
import pandas as pd
import matplotlib.pyplot as plt

# Project paths
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATA_PATH = os.path.join(
    BASE_DIR,
    "data",
    "cleaned_masterfood_beverage_data.csv"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "visuals"
)

REPORT_DIR = os.path.join(
    BASE_DIR,
    "report"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


# Load cleaned dataset
df = pd.read_csv(DATA_PATH)


df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)


# Plot 1: Category-wise wastage
category_waste = (

    df.groupby("category")
    ["wastage_qty"]

    .sum()

    .sort_values(
        ascending=False
    )
)


plt.figure(
    figsize=(10, 6)
)

category_waste.plot(
    kind="bar"
)

plt.title(
    "Total Wastage by Category"
)

plt.xlabel(
    "Category"
)

plt.ylabel(
    "Wastage Quantity"
)

plt.xticks(
    rotation=45,
    ha="right"
)

plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "01_category_wastage.png"
    ),
    dpi=300
)

plt.close()


# Plot 2: Wastage percentage distribution
plt.figure(
    figsize=(10, 6)
)

plt.hist(

    df[
        "wastage_percent"
    ].dropna(),

    bins=30,

    edgecolor="black"
)

plt.title(
    "Distribution of Wastage Percentage"
)

plt.xlabel(
    "Wastage Percentage"
)

plt.ylabel(
    "Frequency"
)

plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "02_wastage_distribution.png"
    ),
    dpi=300
)

plt.close()


# Plot 3: Wastage outliers
plt.figure(
    figsize=(8, 6)
)

plt.boxplot(

    df[
        "wastage_qty"
    ].dropna()
)

plt.title(
    "Box Plot of Wastage Quantity"
)

plt.ylabel(
    "Wastage Quantity"
)

plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "03_wastage_boxplot.png"
    ),
    dpi=300
)

plt.close()


# Plot 4: Monthly wastage trend
monthly_waste = (

    df.dropna(
        subset=["date"]
    )

    .set_index("date")

    .resample("ME")
    ["wastage_qty"]

    .sum()
)


plt.figure(
    figsize=(12, 6)
)

plt.plot(

    monthly_waste.index,

    monthly_waste.values,

    marker="o"
)

plt.title(
    "Monthly Wastage Trend"
)

plt.xlabel(
    "Month"
)

plt.ylabel(
    "Total Wastage Quantity"
)

plt.xticks(
    rotation=45
)

plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "04_monthly_wastage_trend.png"
    ),
    dpi=300
)

plt.close()


# Plot 5: Forecast vs actual demand
sample_df = df.sample(

    min(
        5000,
        len(df)
    ),

    random_state=42
)


plt.figure(
    figsize=(9, 6)
)

plt.scatter(

    sample_df[
        "demand_forecast_qty"
    ],

    sample_df[
        "actual_demand_qty"
    ],

    alpha=0.3
)

plt.title(
    "Forecast Demand vs Actual Demand"
)

plt.xlabel(
    "Demand Forecast Quantity"
)

plt.ylabel(
    "Actual Demand Quantity"
)

plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "05_forecast_vs_actual.png"
    ),
    dpi=300
)

plt.close()


# Plot 6: Wastage reason
reason_waste = (

    df.groupby(
        "wastage_reason"
    )
    ["wastage_qty"]

    .sum()

    .sort_values(
        ascending=False
    )
)


plt.figure(
    figsize=(10, 6)
)

reason_waste.plot(
    kind="bar"
)

plt.title(
    "Wastage Quantity by Reason"
)

plt.xlabel(
    "Wastage Reason"
)

plt.ylabel(
    "Wastage Quantity"
)

plt.xticks(
    rotation=45,
    ha="right"
)

plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "06_wastage_reason.png"
    ),
    dpi=300
)

plt.close()


# Plot 7: Correlation matrix
correlation_columns = [
    "opening_stock_qty",
    "received_qty",
    "closing_stock_qty",
    "reorder_level",
    "lead_time_days",
    "days_to_expiry",
    "storage_temperature_c",
    "demand_forecast_qty",
    "actual_demand_qty",
    "customer_footfall",
    "wastage_qty",
    "wastage_percent",
    "sales_revenue",
    "waste_cost",
    "profit_margin",
    "forecast_accuracy_percent"
]


correlation_matrix = (

    df[
        correlation_columns
    ]

    .corr()
)


plt.figure(
    figsize=(12, 10)
)

plt.imshow(
    correlation_matrix,
    aspect="auto"
)

plt.colorbar()


plt.xticks(

    range(
        len(correlation_columns)
    ),

    correlation_columns,

    rotation=90
)


plt.yticks(

    range(
        len(correlation_columns)
    ),

    correlation_columns
)


plt.title(
    "Correlation Matrix"
)

plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "07_correlation_matrix.png"
    ),
    dpi=300
)

plt.close()


# Save EDA summary
eda_summary = pd.DataFrame({

    "metric": [

        "Total Records",

        "Average Wastage Percentage",

        "Median Wastage Percentage",

        "Total Wastage Quantity",

        "Total Sales Revenue",

        "Total Waste Cost",

        "Average Forecast Accuracy"
    ],

    "value": [

        len(df),

        df[
            "wastage_percent"
        ].mean(),

        df[
            "wastage_percent"
        ].median(),

        df[
            "wastage_qty"
        ].sum(),

        df[
            "sales_revenue"
        ].sum(),

        df[
            "waste_cost"
        ].sum(),

        df[
            "forecast_accuracy_percent"
        ].mean()
    ]
})


eda_summary.to_csv(

    os.path.join(
        REPORT_DIR,
        "eda_summary.csv"
    ),

    index=False
)


print(
    "\nEDA completed successfully."
)

print(
    "7 plots saved to:"
)

print(OUTPUT_DIR)