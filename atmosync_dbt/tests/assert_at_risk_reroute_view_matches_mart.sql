select
    mart.CONTAINER_ID

from {{ ref('mart_spoilage_arbitrage') }} as mart
left join {{ ref('mv_at_risk_reroutes') }} as fast_path
    on mart.CONTAINER_ID = fast_path.CONTAINER_ID

where mart.STATUS = 'RISK'
  and mart.RECOMMENDED_MARKET is not null
  and (
    fast_path.CONTAINER_ID is null
    or fast_path.RECOMMENDED_MARKET <> mart.RECOMMENDED_MARKET
    or fast_path.STATUS <> 'RISK'
  )
