# Bank Marketing data dictionary

One row is a campaign contact in the full additional variant. Source definitions
and units are provided by the [UCI documentation](https://archive.ics.uci.edu/dataset/222/bankmarketing).

| Fields | Interpretation |
| --- | --- |
| age, job, marital, education | Client attributes |
| default, housing, loan | Credit and loan categories, including unknown |
| contact, month, day_of_week | Contact method and calendar attributes |
| duration | Call seconds, excluded from pre-call modelling |
| campaign | Contacts in current campaign, transformed to prior contacts by subtracting one |
| pdays | Days since prior contact, 999 means no prior contact |
| previous, poutcome | Prior campaign contacts and outcome |
| emp.var.rate, cons.price.idx, cons.conf.idx | Economic context indicators |
| euribor3m, nr.employed | Three-month Euribor and employment indicator |
| y | Yes/no term-deposit response |

The model adds previously_contacted, masks the pdays sentinel and retains
unknown categories. Numerical features are imputed and scaled on training data.
The source's older variant has different fields and sentinel conventions.
