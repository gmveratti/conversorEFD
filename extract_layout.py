import pandas as pd
import json

file_path = r'files\Cópia de 01.2025 EFD_CONTRIB18022026162144.xlsx'

def extract_layout():
    try:
        xl = pd.ExcelFile(file_path)
        layout = {}
        for sheet in xl.sheet_names:
            df = pd.read_excel(file_path, sheet_name=sheet, nrows=0)
            layout[sheet] = df.columns.tolist()
        
        with open('layout_metadata.json', 'w') as f:
            json.dump(layout, f, indent=4)
        print("Layout metadata extracted to layout_metadata.json")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    extract_layout()
