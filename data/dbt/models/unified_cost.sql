{{ config(materialized='table') }}

WITH aws_cost AS (
    SELECT 'AWS' as provider, 
           resource_id, 
           cost_amount as cost, 
           billing_date as date 
    FROM raw_aws_billing
),
azure_cost AS (
    SELECT 'Azure' as provider, 
           vm_id as resource_id, 
           pretax_cost as cost, 
           invoice_date as date 
    FROM raw_azure_billing
),
gcp_cost AS (
    SELECT 'GCP' as provider, 
           project_id as resource_id, 
           cost, 
           usage_start_time as date 
    FROM raw_gcp_billing
)

SELECT * FROM aws_cost
UNION ALL
SELECT * FROM azure_cost
UNION ALL
SELECT * FROM gcp_cost
