select
    CONTAINER_ID

from {{ ref('mart_spoilage_arbitrage') }}

where IS_AT_RISK
  and abs(
    ARBITRAGE_MARGIN_PER_KG
    - (
        RECOMMENDED_PRICE_PER_KG
        - ORIGIN_PRICE_PER_KG
        - DISTANCE_TO_RECOMMENDED_MARKET_KM * FREIGHT_INR_PER_KG_KM
    )
  ) > 0.05
