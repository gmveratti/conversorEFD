import pandas as pd
import json

file_path = r'files\consolidado\Cópia de 01.2022 a 06.2022 EFD_CONTRIB19022026093013.xlsx'

def extract():
    print(f"Lendo o arquivo: {file_path}")
    xls = pd.ExcelFile(file_path)
    layout = {}
    
    for sheet in xls.sheet_names:
        df = pd.read_excel(file_path, sheet_name=sheet, nrows=0)
        layout[sheet] = df.columns.tolist()
    
    with open('layout_consolidado.json', 'w', encoding='utf-8') as f:
        json.dump(layout, f, indent=4, ensure_ascii=False)
        
    print("\n✅ Layout extraído com sucesso para 'layout_consolidado.json'!")
    print("\n--- Analisando as 3 colunas extras (Usando a aba I001 como base) ---")
    print(layout.get('I001', []))
    
    print("\n--- Analisando as abas que estão faltando no nosso sistema ---")
    missing_sheets = ['M605', 'M205', 'C110', '1300', 'F600', '0900', 'A100', '1700', '1001']
    for sheet in missing_sheets:
        cols = layout.get(sheet)
        if cols:
            print(f"Aba {sheet}: {cols}")
        else:
            print(f"Aba {sheet}: NÃO ENCONTRADA NO EXCEL!")

if __name__ == '__main__':
    extract()
