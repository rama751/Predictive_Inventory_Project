-- 1. Overall inventory performance

SELECT

    SUM(actual_demand_qty)
    AS total_actual_demand,

    SUM(wastage_qty)
    AS total_wastage_qty,

    ROUND(
        AVG(wastage_percent),
        2
    )
    AS avg_wastage_percent,

    ROUND(
        SUM(sales_revenue),
        2
    )
    AS total_sales_revenue,

    ROUND(
        SUM(waste_cost),
        2
    )
    AS total_waste_cost,

    ROUND(
        AVG(forecast_accuracy_percent),
        2
    )
    AS avg_forecast_accuracy

FROM fact_inventory;



-- 2. Category-wise wastage

SELECT

    p.category,

    SUM(f.wastage_qty)
    AS total_wastage_qty,

    ROUND(
        SUM(f.waste_cost),
        2
    )
    AS total_waste_cost,

    ROUND(
        AVG(f.wastage_percent),
        2
    )
    AS avg_wastage_percent

FROM fact_inventory f

JOIN dim_product p

ON f.product_key = p.product_key

GROUP BY p.category

ORDER BY total_wastage_qty DESC;



-- 3. Wastage reason analysis

SELECT

    wastage_reason,

    COUNT(*)
    AS transaction_count,

    SUM(wastage_qty)
    AS total_wastage_qty,

    ROUND(
        SUM(waste_cost),
        2
    )
    AS total_waste_cost

FROM fact_inventory

GROUP BY wastage_reason

ORDER BY total_waste_cost DESC;



-- 4. Store-wise performance

SELECT

    s.store_location,

    SUM(f.actual_demand_qty)
    AS total_actual_demand,

    SUM(f.wastage_qty)
    AS total_wastage_qty,

    ROUND(
        SUM(f.sales_revenue),
        2
    )
    AS total_sales_revenue,

    ROUND(
        SUM(f.waste_cost),
        2
    )
    AS total_waste_cost

FROM fact_inventory f

JOIN dim_store s

ON f.store_key = s.store_key

GROUP BY s.store_location

ORDER BY total_waste_cost DESC;



-- 5. Supplier and lead-time analysis

SELECT

    s.supplier,

    ROUND(
        AVG(f.lead_time_days),
        2
    )
    AS avg_lead_time_days,

    SUM(f.wastage_qty)
    AS total_wastage_qty,

    ROUND(
        SUM(f.waste_cost),
        2
    )
    AS total_waste_cost

FROM fact_inventory f

JOIN dim_supplier s

ON f.supplier_key = s.supplier_key

GROUP BY s.supplier

ORDER BY total_waste_cost DESC;



-- 6. Monthly demand and wastage trend

SELECT

    d.year,

    d.month,

    d.month_name,

    SUM(f.demand_forecast_qty)
    AS forecast_demand,

    SUM(f.actual_demand_qty)
    AS actual_demand,

    SUM(f.wastage_qty)
    AS total_wastage_qty,

    ROUND(
        SUM(f.sales_revenue),
        2
    )
    AS total_sales_revenue

FROM fact_inventory f

JOIN dim_date d

ON f.date_key = d.date_key

GROUP BY

    d.year,

    d.month,

    d.month_name

ORDER BY

    d.year,

    d.month;



-- 7. Top 10 high-waste products

SELECT

    p.product_name,

    p.category,

    SUM(f.wastage_qty)
    AS total_wastage_qty,

    ROUND(
        SUM(f.waste_cost),
        2
    )
    AS total_waste_cost

FROM fact_inventory f

JOIN dim_product p

ON f.product_key = p.product_key

GROUP BY

    p.product_name,

    p.category

ORDER BY total_wastage_qty DESC

LIMIT 10;



-- 8. Product wastage rank

SELECT

    product_name,

    category,

    total_wastage_qty,

    RANK() OVER (

        PARTITION BY category

        ORDER BY total_wastage_qty DESC

    ) AS wastage_rank

FROM (

    SELECT

        p.product_name,

        p.category,

        SUM(f.wastage_qty)
        AS total_wastage_qty

    FROM fact_inventory f

    JOIN dim_product p

    ON f.product_key = p.product_key

    GROUP BY

        p.product_name,

        p.category
);



-- 9. Promotion impact

SELECT

    promotion_flag,

    SUM(actual_demand_qty)
    AS total_actual_demand,

    SUM(wastage_qty)
    AS total_wastage_qty,

    ROUND(
        AVG(wastage_percent),
        2
    )
    AS avg_wastage_percent,

    ROUND(
        SUM(sales_revenue),
        2
    )
    AS total_sales_revenue

FROM fact_inventory

GROUP BY promotion_flag;



-- 10. Seven-day moving average

SELECT

    transaction_date,

    daily_revenue,

    ROUND(

        AVG(daily_revenue) OVER (

            ORDER BY transaction_date

            ROWS BETWEEN
            6 PRECEDING
            AND CURRENT ROW

        ),

        2

    ) AS seven_day_moving_average

FROM (

    SELECT

        d.date
        AS transaction_date,

        SUM(f.sales_revenue)
        AS daily_revenue

    FROM fact_inventory f

    JOIN dim_date d

    ON f.date_key = d.date_key

    GROUP BY d.date
)

ORDER BY transaction_date;