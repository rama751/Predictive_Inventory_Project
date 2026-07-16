import os
import sqlite3
import pandas as pd

# Project paths
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DB_PATH = os.path.join(
    BASE_DIR,
    "sql",
    "predictive_inventory.db"
)

SQL_FILE_PATH = os.path.join(
    BASE_DIR,
    "sql",
    "analytics_queries.sql"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "report",
    "sql_results"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


# Connect database
connection = sqlite3.connect(
    DB_PATH
)


# Read SQL file
with open(
    SQL_FILE_PATH,
    "r",
    encoding="utf-8"
) as file:

    sql_script = file.read()


queries = [

    query.strip()

    for query in sql_script.split(";")

    if query.strip()
]


print(
    "\n========== SQL ANALYTICS EXECUTION =========="
)

print(
    "Total queries found:",
    len(queries)
)


# Execute each query
for index, query in enumerate(
    queries,
    start=1
):

    try:

        result = pd.read_sql_query(
            query,
            connection
        )

        output_file = os.path.join(

            OUTPUT_DIR,

            f"query_{index:02d}_result.csv"
        )

        result.to_csv(
            output_file,
            index=False
        )

        print(
            f"\nQuery {index}: SUCCESS"
        )

        print(
            "Rows returned:",
            len(result)
        )

        print(
            result.head(10)
            .to_string(index=False)
        )

    except Exception as error:

        print(
            f"\nQuery {index}: FAILED"
        )

        print(
            "Error:",
            error
        )


connection.close()


print(
    "\nSQL query execution completed."
)

print(
    "Results saved to:"
)

print(OUTPUT_DIR)