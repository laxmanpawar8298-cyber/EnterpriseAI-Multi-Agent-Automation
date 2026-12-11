import pandas as pd

def run_data_analyst_agent(uploaded_file) -> str:
    filename = getattr(uploaded_file, "name", "").lower()

    if filename.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    elif filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(uploaded_file)
    else:
        raise ValueError("Upload a CSV or Excel file.")

    if df.empty:
        return "The dataset is empty."

    numeric = df.select_dtypes(include="number")
    summary = numeric.describe().to_string() if not numeric.empty else "No numeric columns."

    return (
        f"Rows: {len(df)}\nColumns: {len(df.columns)}\n"
        f"Column names: {list(df.columns)}\n\n"
        f"Missing values:\n{df.isna().sum().to_string()}\n\n"
        f"Numeric summary:\n{summary}\n\n"
        f"Preview:\n{df.head(10).to_string(index=False)}"
    )
