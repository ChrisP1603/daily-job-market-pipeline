
{{ config(materialized='table') }}

SELECT
    seniority,
    COUNT(DISTINCT job_id) AS total_jobs
FROM {{ ref('int_job_seniority') }}
GROUP BY seniority
