import os
import sqlite3
import pandas as pd

# Project paths
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

CSV_PATH = os.path.join(
    BASE_DIR,
    "data",
    "cleaned_masterfood_beverage_data.csv"
)

DB_PATH = os.path.join(
    BASE_DIR,
    "sql",
    "predictive_inventory.db"
)


# Load cleaned dataset
df = pd.read_csv(CSV_PATH)


# Convert date columns
df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)

df["manufacture_date"] = pd.to_datetime(
    df["manufacture_date"],
    errors="coerce"
)

df["expiry_date"] = pd.to_datetime(
    df["expiry_date"],
    errors="coerce"
)


# Create product dimension
dim_product = (

    df[
        [
            "product_id",
            "product_name",
            "category"
        ]
    ]

    .drop_duplicates()

    .reset_index(
        drop=True
    )
)


dim_product.insert(

    0,

    "product_key",

    range(
        1,
        len(dim_product) + 1
    )
)


# Create supplier dimension
dim_supplier = (

    df[
        [
            "supplier"
        ]
    ]

    .drop_duplicates()

    .reset_index(
        drop=True
    )
)


dim_supplier.insert(

    0,

    "supplier_key",

    range(
        1,
        len(dim_supplier) + 1
    )
)


# Create store dimension
dim_store = (

    df[
        [
            "store_location"
        ]
    ]

    .drop_duplicates()

    .reset_index(
        drop=True
    )
)


dim_store.insert(

    0,

    "store_key",

    range(
        1,
        len(dim_store) + 1
    )
)


# Create date dimension
dim_date = pd.DataFrame({

    "date":

    df["date"]
    .dropna()
    .drop_duplicates()
})


dim_date = (

    dim_date

    .sort_values("date")

    .reset_index(
        drop=True
    )
)


dim_date["date_key"] = (

    dim_date["date"]

    .dt.strftime("%Y%m%d")

    .astype(int)
)


dim_date["year"] = (

    dim_date["date"]
    .dt.year
)


dim_date["month"] = (

    dim_date["date"]
    .dt.month
)


dim_date["month_name"] = (

    dim_date["date"]
    .dt.month_name()
)


dim_date["quarter"] = (

    dim_date["date"]
    .dt.quarter
)


dim_date["day"] = (

    dim_date["date"]
    .dt.day
)


dim_date["day_name"] = (

    dim_date["date"]
    .dt.day_name()
)


# Add dimension keys to fact table
fact_inventory = df.merge(

    dim_product,

    on=[
        "product_id",
        "product_name",
        "category"
    ],

    how="left"
)


fact_inventory = fact_inventory.merge(

    dim_supplier,

    on="supplier",

    how="left"
)


fact_inventory = fact_inventory.merge(

    dim_store,

    on="store_location",

    how="left"
)


fact_inventory["date_key"] = (

    fact_inventory["date"]

    .dt.strftime("%Y%m%d")

    .astype("Int64")
)


# Select fact table columns
fact_columns = [

    "transaction_id",

    "date_key",

    "product_key",

    "supplier_key",

    "store_key",

    "manufacture_date",

    "expiry_date",

    "opening_stock_qty",

    "received_qty",

    "closing_stock_qty",

    "reorder_level",

    "lead_time_days",

    "shelf_life_days",

    "days_to_expiry",

    "storage_condition",

    "storage_temperature_c",

    "demand_forecast_qty",

    "actual_demand_qty",

    "customer_footfall",

    "promotion_flag",

    "weather_condition",

    "season",

    "wastage_qty",

    "wastage_reason",

    "unit_cost_price",

    "unit_selling_price",

    "discount_percent",

    "sales_revenue",

    "waste_cost",

    "profit_margin",

    "available_stock_qty",

    "wastage_percent",

    "forecast_error",

    "absolute_forecast_error",

    "forecast_accuracy_percent",

    "stock_status",

    "expiry_risk"
]


fact_inventory = fact_inventory[
    fact_columns
]


# Convert datetime to text for SQLite
fact_inventory["manufacture_date"] = (

    fact_inventory[
        "manufacture_date"
    ]

    .dt.strftime("%Y-%m-%d")
)


fact_inventory["expiry_date"] = (

    fact_inventory[
        "expiry_date"
    ]

    .dt.strftime("%Y-%m-%d")
)


dim_date["date"] = (

    dim_date["date"]

    .dt.strftime("%Y-%m-%d")
)


# Create SQLite database
connection = sqlite3.connect(
    DB_PATH
)


# Save tables
dim_product.to_sql(

    "dim_product",

    connection,

    if_exists="replace",

    index=False
)


dim_supplier.to_sql(

    "dim_supplier",

    connection,

    if_exists="replace",

    index=False
)


dim_store.to_sql(

    "dim_store",

    connection,

    if_exists="replace",

    index=False
)


dim_date.to_sql(

    "dim_date",

    connection,

    if_exists="replace",

    index=False
)


fact_inventory.to_sql(

    "fact_inventory",

    connection,

    if_exists="replace",

    index=False,

    chunksize=5000
)


connection.close()


print(
    "\n========== DATABASE CREATED =========="
)

print(
    "Database path:",
    DB_PATH
)


print("\nTables created:")

print(
    "1. dim_product:",
    len(dim_product),
    "rows"
)

print(
    "2. dim_supplier:",
    len(dim_supplier),
    "rows"
)

print(
    "3. dim_store:",
    len(dim_store),
    "rows"
)

print(
    "4. dim_date:",
    len(dim_date),
    "rows"
)

print(
    "5. fact_inventory:",
    len(fact_inventory),
    "rows"
)


print(
    "\nStar schema database creation completed."
)