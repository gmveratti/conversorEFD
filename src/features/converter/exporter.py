import pandas as pd
from typing import Dict, List

class ExcelExporter:
    def __init__(self, output_path: str):
        self.output_path = output_path

    def export(self, data: Dict[str, List[Dict[str, str]]]):
        """
        Exporta os dados mapeados para um arquivo Excel com múltiplas abas.
        data: { 'SheetName': [ {'Col1': 'Val1', ...}, ... ] }
        """
        print(f"Gerando arquivo Excel em: {self.output_path}")
        with pd.ExcelWriter(self.output_path, engine='openpyxl') as writer:
            for sheet_name, rows in data.items():
                if not rows:
                    continue
                df = pd.DataFrame(rows)
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        print("Exportação concluída com sucesso.")
