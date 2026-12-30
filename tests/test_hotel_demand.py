import pandas as pd
import pytest
from hotel_demand.pipeline import prepare_bookings

def sample_bookings():
    return pd.DataFrame({"hotel":["Resort Hotel","City Hotel"],"is_canceled":[0,1],"lead_time":[20,45],"arrival_date_year":[2017,2017],"arrival_date_month":["January","February"],"arrival_date_day_of_month":[15,10],"stays_in_weekend_nights":[1,0],"stays_in_week_nights":[2,2],"adr":[120.0,150.0],"reservation_status":["Check-Out","Canceled"],"market_segment":["Online TA",None]})

def test_prepare_derives_month_and_nights():
    result=prepare_bookings(sample_bookings()); assert result.loc[0,"arrival_month"]=="2017-01"; assert result.loc[0,"total_nights"]==3

def test_revenue_proxy_only_includes_completed_stays():
    result=prepare_bookings(sample_bookings()); assert result.loc[0,"estimated_room_revenue"]==pytest.approx(360); assert result.loc[1,"estimated_room_revenue"]==0

def test_missing_segment_is_labelled():
    result=prepare_bookings(sample_bookings()); assert result.loc[1,"market_segment"]=="Unknown"

def test_invalid_schema_fails():
    with pytest.raises(ValueError,match="missing required columns"): prepare_bookings(pd.DataFrame({"hotel":["City Hotel"]}))
