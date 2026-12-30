import pandas as pd
from bank_marketing.analysis import prepare_xy

def test_duration_is_removed_to_prevent_target_leakage():
    frame=pd.DataFrame({"age":[30,40],"duration":[100,200],"y":["no","yes"]})
    X,y=prepare_xy(frame); assert "duration" not in X.columns; assert y.tolist()==[0,1]
