import pandas as pd

RAW = r"C:\projects\nz-credit-risk-lab\data\accepted_2007_to_2018Q4.csv"
OUT = r"C:\projects\nz-credit-risk-lab\data\loans_36m_2012_2015.parquet"

COLS = ["id", "loan_amnt", "term", "int_rate", "grade", "sub_grade",
        "emp_length", "home_ownership", "annual_inc", "purpose",
        "dti", "issue_d", "loan_status"]

EMP_MAP = {"< 1 year": 0, "1 year": 1, "2 years": 2, "3 years": 3,
           "4 years": 4, "5 years": 5, "6 years": 6, "7 years": 7,
           "8 years": 8, "9 years": 9, "10+ years": 10}

# 1. Load only the columns known at application time
df = pd.read_csv(RAW, usecols=COLS, low_memory=False)
print("Loaded:", df.shape)

# 2. Keep 36-month loans issued 2012-2015
df["issue_d"] = pd.to_datetime(df["issue_d"], format="%b-%Y", errors="coerce")
mask = (df["term"].str.strip() == "36 months") & (df["issue_d"].dt.year.between(2012, 2015))
df = df[mask].copy()

# 3. Keep loans with a known outcome
df = df[df["loan_status"].isin(["Fully Paid", "Charged Off", "Default"])].copy()

# 4. Target: 1 = bad, 0 = good
df["bad"] = df["loan_status"].isin(["Charged Off", "Default"]).astype(int)

# 5. Employment length as a number, plus a missing flag
df["emp_years"] = df["emp_length"].map(EMP_MAP)
df["emp_missing"] = df["emp_length"].isnull().astype(int)

# 6. Drop the 2 rows with missing dti
df = df.dropna(subset=["dti"]).copy()

# 7. Save
df.to_parquet(OUT, index=False)
print("Final:", df.shape)
print("Bad rate:", round(df["bad"].mean(), 4))