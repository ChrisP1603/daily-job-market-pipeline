WITH source_data AS (

    SELECT
        JOB_GUID,
        SOURCE,
        BATCH_ID,
        RAW_DATA,
        INGESTED_AT

    FROM {{ source('himalayas', 'job_postings') }}

),

renamed AS (

    SELECT

        -- Job identifiers
        JOB_GUID AS job_id,
        SOURCE AS source,
        BATCH_ID AS batch_id,

        -- Job information
        RAW_DATA:title::VARCHAR AS job_title,
        RAW_DATA:excerpt::VARCHAR AS job_excerpt,
        RAW_DATA:description::VARCHAR AS job_description,

        -- Company information
        RAW_DATA:companyName::VARCHAR AS company_name,
        RAW_DATA:companySlug::VARCHAR AS company_slug,

        -- Employment information
        RAW_DATA:employmentType::VARCHAR AS employment_type,
        RAW_DATA:seniority::VARCHAR AS seniority,

        -- Salary information
        TRY_TO_NUMBER(RAW_DATA:minSalary::VARCHAR) AS min_salary,
        TRY_TO_NUMBER(RAW_DATA:maxSalary::VARCHAR) AS max_salary,
        RAW_DATA:currency::VARCHAR AS currency,
        RAW_DATA:salaryPeriod::VARCHAR AS salary_period,

        -- Dates
        TO_TIMESTAMP_NTZ(
            TRY_TO_NUMBER(RAW_DATA:pubDate::VARCHAR)
        ) AS published_at,

        TO_TIMESTAMP_NTZ(
            TRY_TO_NUMBER(RAW_DATA:expiryDate::VARCHAR)
        ) AS expires_at,

        -- Additional information
        RAW_DATA:applicationLink::VARCHAR AS application_link,

        -- Pipeline metadata
        INGESTED_AT AS ingested_at

    FROM source_data

)

SELECT *
FROM renamed