import pandas as pd

file_path = r'files\Cópia de 01.2025 EFD_CONTRIB18022026162144.xlsx'

def analyze_sheet_detail(sheet_name, n_rows=10):
    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name, nrows=n_rows)
        print(f"\n--- Sheet: {sheet_name} ---")
        print(f"Columns: {df.columns.tolist()}")
        print(f"Data:\n{df.to_string(index=False)}")
    except Exception as e:
        print(f"Error analyzing {sheet_name}: {e}")

analyze_sheet_detail('C170', 5)
analyze_sheet_detail('C175', 5)
