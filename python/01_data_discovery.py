import pandas as pd
import os

# Get project root folder
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

# Dataset path
DATA_PATH = os.path.join(
    BASE_DIR,
    "data",
    "MasterFood_Beverage_Data.csv"
)

# Load dataset
df = pd.read_csv(DATA_PATH)

print("\n========== DATASET OVERVIEW ==========")

print("Number of rows:", df.shape[0])
print("Number of columns:", df.shape[1])


print("\n========== COLUMN NAMES ==========")

for i, column in enumerate(
    df.columns,
    start=1
):
    print(f"{i}. {column}")


print("\n========== FIRST 5 ROWS ==========")

print(df.head())


print("\n========== DATA TYPES ==========")

print(df.dtypes)


print("\n========== MISSING VALUES ==========")

print(df.isnull().sum())


print("\n========== DUPLICATE ROWS ==========")

print(
    "Number of duplicate rows:",
    df.duplicated().sum()
)


print("\n========== BASIC STATISTICS ==========")

print(
    df.describe(
        include="all"
    )
)


print(
    "\nData discovery completed successfully."
)