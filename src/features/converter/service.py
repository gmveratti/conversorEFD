import logging
from typing import Any, Dict, List

from src.core.parser import SpedParser
from src.core.context import SpedHierarchyTracker
from .config import REGISTRY, SheetConfig
from .exporter import ExcelExporter
from src.shared.utils import parse_sped_value

logger = logging.getLogger(__name__)


class ConverterService:
    def __init__(self, parser: SpedParser, exporter: ExcelExporter):
        self.parser = parser
        self.exporter = exporter
        self.hierarchy = SpedHierarchyTracker()
        self.output_data: Dict[str, List[Dict[str, Any]]] = {
            name: [] for name in REGISTRY.all_names
        }

    def process(self) -> None:
        logger.info("Starting SPED file processing...")

        for record in self.parser.parse():
            self.hierarchy.update(record)

            # O(1) lookup instead of iterating all configs
            for config in REGISTRY.get_by_reg(record.reg):
                row = self._map_record(record, config)
                self.output_data[config.name].append((row, record))
                
                if record.parent:
                    record.parent.has_exported_children = True

        final_output = {}
        for sheet_name, rows in self.output_data.items():
            filtered = []
            for row, rec in rows:
                if rec.has_exported_children and sheet_name in ["C100", "D100"]:
                    continue
                filtered.append(row)
            final_output[sheet_name] = filtered

        self.exporter.export(final_output)

    def _map_record(self, record, config: SheetConfig) -> Dict[str, Any]:
        row: Dict[str, Any] = {}
        for mapping in config.mappings:
            if mapping.source_reg == config.main_reg:
                source_rec = record
            else:
                source_rec = self.hierarchy.get_record(mapping.source_reg)

            if source_rec:
                raw_value = source_rec.get_field(mapping.field_index)
                row[mapping.column_name] = parse_sped_value(raw_value, mapping.column_name)
            else:
                row[mapping.column_name] = ""
        return row
