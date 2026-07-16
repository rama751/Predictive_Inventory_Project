import os
import pandas as pd
import numpy as np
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

OUTPUT_PATH = os.path.join(
    BASE_DIR,
    "report",
    "product_segmentation.csv"
)

VISUAL_PATH = os.path.join(
    BASE_DIR,
    "visuals",
    "08_product_segments.png"
)


# Load cleaned dataset
df = pd.read_csv(DATA_PATH)


df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)


analysis_date = (

    df["date"].max()

    + pd.Timedelta(
        days=1
    )
)


# Product-level aggregation
product_summary = (

    df.groupby(
        [
            "product_id",
            "product_name",
            "category"
        ]
    )

    .agg(

        last_transaction_date=(
            "date",
            "max"
        ),

        frequency=(
            "transaction_id",
            "count"
        ),

        monetary=(
            "sales_revenue",
            "sum"
        ),

        total_wastage=(
            "wastage_qty",
            "sum"
        ),

        total_waste_cost=(
            "waste_cost",
            "sum"
        ),

        average_forecast_accuracy=(
            "forecast_accuracy_percent",
            "mean"
        )
    )

    .reset_index()
)


# Recency calculation
product_summary["recency"] = (

    analysis_date

    - product_summary[
        "last_transaction_date"
    ]

).dt.days


# R score
product_summary["r_score"] = pd.qcut(

    product_summary[
        "recency"
    ].rank(
        method="first"
    ),

    4,

    labels=[
        4,
        3,
        2,
        1
    ]
).astype(int)


# F score
product_summary["f_score"] = pd.qcut(

    product_summary[
        "frequency"
    ].rank(
        method="first"
    ),

    4,

    labels=[
        1,
        2,
        3,
        4
    ]
).astype(int)


# M score
product_summary["m_score"] = pd.qcut(

    product_summary[
        "monetary"
    ].rank(
        method="first"
    ),

    4,

    labels=[
        1,
        2,
        3,
        4
    ]
).astype(int)


# Total RFM score
product_summary["rfm_score"] = (

    product_summary["r_score"]

    + product_summary["f_score"]

    + product_summary["m_score"]
)


# Segment creation
product_summary["segment"] = np.select(

    [
        product_summary[
            "rfm_score"
        ] >= 10,

        product_summary[
            "rfm_score"
        ] >= 8,

        product_summary[
            "rfm_score"
        ] >= 6
    ],

    [
        "High Value Products",

        "Stable Products",

        "Needs Attention"
    ],

    default="Low Value Products"
)


# Save segmentation result
product_summary.to_csv(
    OUTPUT_PATH,
    index=False
)


# Segment plot
segment_count = (

    product_summary[
        "segment"
    ]

    .value_counts()
)


plt.figure(
    figsize=(9, 6)
)

segment_count.plot(
    kind="bar"
)

plt.title(
    "Product Segmentation"
)

plt.xlabel(
    "Product Segment"
)

plt.ylabel(
    "Number of Products"
)

plt.xticks(
    rotation=30,
    ha="right"
)

plt.tight_layout()

plt.savefig(
    VISUAL_PATH,
    dpi=300
)

plt.close()


print(
    "\nProduct segmentation completed."
)

print(
    product_summary[
        "segment"
    ].value_counts()
)

print(
    "\nSegmentation file saved to:"
)

print(OUTPUT_PATH)

print(
    "\nSegmentation plot saved to:"
)

print(VISUAL_PATH)