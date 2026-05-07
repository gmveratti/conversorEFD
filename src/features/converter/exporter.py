import logging
import pandas as pd
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class ExcelExporter:
    def __init__(self, output_path: str):
        self.output_path = output_path

    def export(self, data: Dict[str, List[Dict[str, Any]]]) -> None:
        """
        Exporta os dados mapeados para um arquivo Excel com múltiplas abas.
        data: { 'SheetName': [ {'Col1': 'Val1', ...}, ... ] }
        """
        logger.info("Generating Excel file at: %s", self.output_path)
        with pd.ExcelWriter(self.output_path, engine='openpyxl') as writer:
            for sheet_name, rows in data.items():
                if not rows:
                    continue
                df = pd.DataFrame(rows)
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        logger.info("Export completed successfully.")
