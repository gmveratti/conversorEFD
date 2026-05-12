import pandas as pd

file_path = r'files\Cópia de 01.2025 EFD_CONTRIB18022026162144.xlsx'

try:
    xl = pd.ExcelFile(file_path)
    print(f"Sheet names: {xl.sheet_names}")
    
    for sheet in xl.sheet_names:
        df = pd.read_excel(file_path, sheet_name=sheet, nrows=5)
        print(f"\nSheet: {sheet}")
        print(f"Columns: {df.columns.tolist()}")
        print(f"First 2 rows:\n{df.head(2).to_string()}")
except Exception as e:
    print(f"Error: {e}")
