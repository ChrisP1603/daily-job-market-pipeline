WITH ranked_jobs AS (

    SELECT
        job_id,
        job_title,
        job_excerpt,
        job_description,
        company_name,
        company_slug,
        employment_type,
        seniority,
        min_salary,
        max_salary,
        currency,
        salary_period,
        published_at,
        expires_at,
        application_link,
        source,
        batch_id,
        ingested_at,

        ROW_NUMBER() OVER (
            PARTITION BY job_id
            ORDER BY ingested_at DESC, batch_id DESC
        ) AS row_num

    FROM {{ ref('stg_himalayas_jobs') }}

),

latest_jobs AS (

    SELECT
        job_id,
        job_title,
        job_excerpt,
        job_description,
        company_name,
        company_slug,
        employment_type,
        seniority,
        min_salary,
        max_salary,
        currency,
        salary_period,
        published_at,
        expires_at,
        application_link,
        source,
        batch_id,
        ingested_at

    FROM ranked_jobs

    WHERE row_num = 1

)

SELECT *
FROM latest_jobs