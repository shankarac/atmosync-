select
    CONTAINER_ID

from {{ ref('mart_spoilage_arbitrage') }}

where IS_AT_RISK
  and (
    RECOMMENDED_MARKET is null
    or RECOMMENDED_ACTION not in ('REROUTE', 'KEEP')
  )
