import pandas as pd
from online_retail.analysis import prepare_transactions, calculate_rfm

def test_returns_are_separated_and_sales_are_positive():
    frame=pd.DataFrame({"Invoice":["100","C101"],"Quantity":[2,-1],"InvoiceDate":["2011-01-01","2011-01-02"],"Price":[5,5],"Customer ID":[1,1],"Country":["UK","UK"]})
    sales,returns=prepare_transactions(frame); assert len(sales)==1 and len(returns)==1; assert sales.iloc[0]["line_value"]==10

def test_rfm_is_generated_for_customer():
    sales=pd.DataFrame({"customer_id":["1","1","2"],"invoice":["a","b","c"],"invoice_date":pd.to_datetime(["2011-01-01","2011-01-03","2011-01-02"]),"line_value":[10,20,5]})
    rfm=calculate_rfm(sales); assert set(rfm["customer_id"])=={"1","2"}; assert rfm.loc[rfm.customer_id=="1","frequency_orders"].iloc[0]==2
