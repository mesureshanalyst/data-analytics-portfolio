import pandas as pd
import pytest
from online_retail.analysis import prepare_transactions, calculate_rfm, classify_lines, cohort_retention, load_input

def test_returns_are_separated_and_sales_are_positive():
    frame=pd.DataFrame({"Invoice":["100","C101"],"Quantity":[2,-1],"InvoiceDate":["2011-01-01","2011-01-02"],"Price":[5,5],"Customer ID":[1,1],"Country":["UK","UK"]})
    sales,returns=prepare_transactions(frame); assert len(sales)==1 and len(returns)==1; assert sales.iloc[0]["line_value"]==10

def test_rfm_is_generated_for_customer():
    sales=pd.DataFrame({"customer_id":["1","1","2"],"invoice":["a","b","c"],"invoice_date":pd.to_datetime(["2011-01-01","2011-01-03","2011-01-02"]),"line_value":[10,20,5]})
    rfm=calculate_rfm(sales); assert set(rfm["customer_id"])=={"1","2"}; assert rfm.loc[rfm.customer_id=="1","frequency_orders"].iloc[0]==2


def fixture_lines():
    return pd.DataFrame({
        "Invoice": ["1", "2", "C3", "4", "5", "6", "7", "8"],
        "Quantity": [2, 1, -1, 1, 1, 1, 1, 1], "Price": [5, 5, 5, 0, -1, 2, 3, 4],
        "InvoiceDate": ["2010-01-01", "2010-02-01", "2010-02-02", "2010-01-01",
                        "2010-01-01", "bad", "2010-01-03", "2010-02-03"],
        "Customer ID": [1, 1, 1, 1, 1, 1, None, 2], "Country": ["UK"] * 8,
        "StockCode": ["A"] * 8})


def test_reconciliation_and_cutoff():
    lines = classify_lines(fixture_lines())
    assert lines.line_class.value_counts().to_dict() == {
        "excluded": 3, "positive_sale": 4, "return_or_cancellation": 1}
    sales, _ = prepare_transactions(fixture_lines())
    result = calculate_rfm(sales, "2010-02-01")
    assert len(result) == 1
    assert result.iloc[0].frequency_orders == 1
    assert result.iloc[0].monetary_value == 10
    assert result.iloc[0].recency_days == 31


def test_cohort_denominator_and_single_customer():
    sales, _ = prepare_transactions(fixture_lines())
    cohorts = cohort_retention(sales)
    january = cohorts[cohorts.cohort == "2010-01"]
    assert january.cohort_size.tolist() == [1, 1]
    assert january.retention.tolist() == [1, 1]
    assert len(calculate_rfm(sales.iloc[:1])) == 1
    with pytest.raises(ValueError):
        calculate_rfm(sales, "2000-01-01")


def test_excel_sheets(tmp_path):
    path = tmp_path / "retail.xlsx"
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for sheet in ["Year 2009-2010", "Year 2010-2011"]:
            fixture_lines().iloc[:1].to_excel(writer, sheet_name=sheet, index=False)
    data, metadata = load_input(path)
    assert len(data) == 2
    assert len(metadata["sheets"]) == 2
