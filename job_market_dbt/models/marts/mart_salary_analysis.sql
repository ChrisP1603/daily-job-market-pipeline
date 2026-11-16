
{{ config(materialized='table') }}

SELECT
    currency,
    salary_period,

    COUNT(*) AS total_jobs_with_salary,

    COUNT(min_salary) AS jobs_with_min_salary,
    COUNT(max_salary) AS jobs_with_max_salary,

    ROUND(AVG(min_salary), 2) AS avg_min_salary,
    ROUND(AVG(max_salary), 2) AS avg_max_salary,

    MIN(min_salary) AS lowest_min_salary,
    MAX(max_salary) AS highest_max_salary

FROM {{ ref('dim_jobs') }}

WHERE currency IS NOT NULL
  AND salary_period IS NOT NULL
  AND (
      min_salary IS NOT NULL
      OR max_salary IS NOT NULL
  )

GROUP BY
    currency,
    salary_period
