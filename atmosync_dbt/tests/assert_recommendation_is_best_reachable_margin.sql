with best_reachable as (

    select
        CONTAINER_ID,
        max(ARBITRAGE_MARGIN_PER_KG) as BEST_MARGIN

    from {{ ref('int_arbitrage_margin') }}
    where IS_REACHABLE
    group by CONTAINER_ID

)

select
    decision.CONTAINER_ID

from {{ ref('mart_spoilage_arbitrage') }} as decision
inner join best_reachable
    on decision.CONTAINER_ID = best_reachable.CONTAINER_ID

where decision.IS_AT_RISK
  and abs(decision.ARBITRAGE_MARGIN_PER_KG - best_reachable.BEST_MARGIN) > 0.05
