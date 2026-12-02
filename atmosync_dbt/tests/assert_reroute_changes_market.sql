select
    CONTAINER_ID

from {{ ref('mart_spoilage_arbitrage') }}

where RECOMMENDED_ACTION = 'REROUTE'
  and upper(trim(RECOMMENDED_MARKET)) = upper(trim(DESTINATION))
