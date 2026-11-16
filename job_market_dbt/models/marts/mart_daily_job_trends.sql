
{{ config(materialized='table') }}

SELECT
    CAST(published_at AS DATE) AS publication_date,

    COUNT(DISTINCT job_id) AS total_jobs,

    COUNT(DISTINCT company_slug) AS total_companies,

    COUNT_IF(
        min_salary IS NOT NULL
        OR max_salary IS NOT NULL
    ) AS jobs_with_salary,

    ROUND(
        100.0 * COUNT_IF(
            min_salary IS NOT NULL
            OR max_salary IS NOT NULL
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS salary_transparency_pct

FROM {{ ref('dim_jobs') }}

WHERE published_at IS NOT NULL

GROUP BY
    CAST(published_at AS DATE)
