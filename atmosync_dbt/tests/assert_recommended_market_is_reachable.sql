select
    CONTAINER_ID

from {{ ref('mart_spoilage_arbitrage') }}

where IS_AT_RISK
  and HOURS_TO_RECOMMENDED_MARKET > TIME_TO_SPOILAGE_HOURS + 0.01
