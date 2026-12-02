select
    status.CONTAINER_ID

from {{ ref('mart_container_status') }} as status
inner join {{ ref('mart_route_history') }} as history
    on status.CONTAINER_ID = history.CONTAINER_ID
    and status.LAST_RECORDED_AT = history.RECORDED_AT

where status.STATUS <> history.STATUS
