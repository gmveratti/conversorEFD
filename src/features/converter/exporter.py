import logging
import re
from datetime import date, datetime, time
from numbers import Number
from typing import Any, Dict, List

import pandas as pd
import xlsxwriter

logger = logging.getLogger(__name__)


class ExcelExporter:
    DATE_FORMAT = "mm-dd-yy"
    MONEY_FORMAT = "#,##0.00"
    TEXT_FORMAT = "@"
    DEFAULT_COLUMN_WIDTH = 12.25
    COMPACT_COLUMN_WIDTH = 8.4

    def __init__(self, output_path: str):
        self.output_path = output_path

    def export(self, data: Dict[str, List[Dict[str, Any]]]) -> None:
        """
        Exporta os dados mapeados para um arquivo Excel com multiplas abas.
        data: { 'SheetName': [ {'Col1': 'Val1', ...}, ... ] }
        """
        logger.info("Generating Excel file at: %s", self.output_path)
        workbook = xlsxwriter.Workbook(
            self.output_path,
            {"strings_to_numbers": False, "strings_to_urls": False},
        )
        formats = self._build_formats(workbook)

        try:
            for sheet_name, rows in data.items():
                if not rows:
                    continue
                df = pd.DataFrame(rows)
                self._write_worksheet(workbook, formats, sheet_name, df)
        finally:
            workbook.close()
        logger.info("Export completed successfully.")

    def _build_formats(self, workbook) -> Dict[str, Any]:
        base = {"font_name": "Calibri", "font_size": 10, "align": "center"}
        return {
            "header_text": workbook.add_format(
                {**base, "bold": True, "num_format": self.TEXT_FORMAT}
            ),
            "header_date": workbook.add_format(
                {**base, "bold": True, "num_format": self.DATE_FORMAT}
            ),
            "header_money": workbook.add_format(
                {**base, "bold": True, "num_format": self.MONEY_FORMAT}
            ),
            "body_text": workbook.add_format({**base, "num_format": self.TEXT_FORMAT}),
            "body_date": workbook.add_format({**base, "num_format": self.DATE_FORMAT}),
            "body_money": workbook.add_format({**base, "num_format": self.MONEY_FORMAT}),
        }

    def _write_worksheet(
        self,
        workbook,
        formats: Dict[str, Any],
        sheet_name: str,
        df: pd.DataFrame,
    ) -> None:
        worksheet = workbook.add_worksheet(sheet_name)
        columns = [str(column) for column in df.columns]

        for column_idx, column_name in enumerate(columns):
            format_kind = self._format_kind_for(column_name)
            header_format = formats[f"header_{format_kind}"]
            body_format = formats[f"body_{format_kind}"]
            width = (
                self.COMPACT_COLUMN_WIDTH
                if self._is_compact_column(column_name)
                else self.DEFAULT_COLUMN_WIDTH
            )

            worksheet.write(0, column_idx, self._display_header(column_name), header_format)
            worksheet.set_column(column_idx, column_idx, width, body_format)

        if columns:
            worksheet.autofilter(0, 0, 0, len(columns) - 1)

        column_formats = [formats[f"body_{self._format_kind_for(column)}"] for column in columns]
        for row_idx, row in enumerate(df.itertuples(index=False, name=None), start=1):
            for column_idx, value in enumerate(row):
                self._write_cell(worksheet, row_idx, column_idx, value, column_formats[column_idx])

    def _write_cell(
        self,
        worksheet,
        row_idx: int,
        column_idx: int,
        value: Any,
        cell_format: Any,
    ) -> None:
        if value is None:
            worksheet.write_blank(row_idx, column_idx, None, cell_format)
            return
        if self._is_missing(value):
            worksheet.write_blank(row_idx, column_idx, None, cell_format)
            return
        if value == "":
            worksheet.write_blank(row_idx, column_idx, None, cell_format)
            return
        if isinstance(value, pd.Timestamp):
            value = value.to_pydatetime()
        if isinstance(value, datetime):
            worksheet.write_datetime(row_idx, column_idx, value, cell_format)
            return
        if isinstance(value, date):
            worksheet.write_datetime(row_idx, column_idx, datetime.combine(value, time()), cell_format)
            return
        if isinstance(value, bool):
            worksheet.write_boolean(row_idx, column_idx, value, cell_format)
            return
        if isinstance(value, Number):
            worksheet.write_number(row_idx, column_idx, value, cell_format)
            return
        worksheet.write_string(row_idx, column_idx, str(value), cell_format)

    def _is_missing(self, value: Any) -> bool:
        try:
            return bool(pd.isna(value))
        except (TypeError, ValueError):
            return False

    def _display_header(self, column_name: str) -> str:
        """Match Excel references where duplicate pandas headers display without .1/.2."""
        return re.sub(r"\.\d+$", "", column_name)

    def _number_format_for(self, column_name: str) -> str:
        return {
            "date": self.DATE_FORMAT,
            "money": self.MONEY_FORMAT,
            "text": self.TEXT_FORMAT,
        }[self._format_kind_for(column_name)]

    def _format_kind_for(self, column_name: str) -> str:
        normalized = self._display_header(column_name).upper()
        if normalized.startswith("ID_DT_") or normalized.startswith("DT_"):
            return "date"
        if normalized.startswith("VL_"):
            return "money"
        return "text"

    def _is_compact_column(self, column_name: str) -> bool:
        normalized = self._display_header(column_name).upper()
        return (
            normalized.startswith("ID_DT_")
            or normalized == "ID_CNPJ"
            or normalized.startswith("DT_")
            or normalized.startswith("VL_")
            or normalized.startswith("ALIQ_")
        )
