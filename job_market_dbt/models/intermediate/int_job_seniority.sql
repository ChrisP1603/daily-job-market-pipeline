
{{ config(materialized='view') }}

SELECT
    jobs.job_id,
    TRIM(seniority_level.value::VARCHAR) AS seniority
FROM {{ ref('dim_jobs') }} AS jobs,
LATERAL FLATTEN(
    INPUT => TRY_PARSE_JSON(jobs.seniority)
) AS seniority_level
WHERE seniority_level.value IS NOT NULL
