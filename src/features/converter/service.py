from typing import Dict, List
from src.core.parser import SpedParser
from src.core.context import ContextManager
from .config import MAPS, SheetConfig
from .exporter import ExcelExporter

from src.shared.utils import parse_sped_value

class ConverterService:
    def __init__(self, parser: SpedParser, exporter: ExcelExporter):
        self.parser = parser
        self.exporter = exporter
        self.context = ContextManager()
        self.output_data: Dict[str, List[Dict[str, Any]]] = {name: [] for name in MAPS.keys()}

    def process(self):
        print("Iniciando processamento do arquivo SPED...")
        
        for record in self.parser.parse():
            self.context.update(record)
            
            # Verifica se este registro é o gatilho para alguma aba
            for sheet_name, config in MAPS.items():
                if record.reg == config.main_reg:
                    row = self._map_record(record, config)
                    self.output_data[sheet_name].append(row)

        self.exporter.export(self.output_data)

    def _map_record(self, record, config: SheetConfig) -> Dict[str, Any]:
        row = {}
        for mapping in config.mappings:
            source_rec = None
            if mapping.source_reg == config.main_reg:
                source_rec = record
            else:
                source_rec = self.context.context.get(mapping.source_reg)
            
            if source_rec:
                raw_value = source_rec.get_field(mapping.field_index)
                row[mapping.column_name] = parse_sped_value(raw_value, mapping.column_name)
            else:
                row[mapping.column_name] = ""
        return row
