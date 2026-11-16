
{{ config(materialized='table') }}

SELECT
    company_slug,
    MAX(company_name) AS company_name,
    COUNT(DISTINCT job_id) AS total_jobs,
    COUNT_IF(min_salary IS NOT NULL OR max_salary IS NOT NULL) AS jobs_with_salary,
    MAX(published_at) AS latest_job_published_at
FROM {{ ref('dim_jobs') }}
WHERE company_slug IS NOT NULL
GROUP BY company_slug
