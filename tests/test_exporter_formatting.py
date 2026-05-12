from datetime import date

from openpyxl import load_workbook

from src.features.converter.exporter import ExcelExporter


def test_exporter_applies_reference_like_formatting(tmp_path):
    output_path = tmp_path / "formatted.xlsx"
    exporter = ExcelExporter(str(output_path))

    exporter.export(
        {
            "C100": [
                {
                    "ID_DT_INI": date(2025, 1, 1),
                    "ID_DT_FIN": date(2025, 1, 31),
                    "ID_CNPJ": "08792763000124",
                    "REG": "C100",
                    "REG.1": "C010",
                    "DT_DOC": date(2025, 1, 15),
                    "VL_DOC": 1234.56,
                    "ALIQ_PIS": "1,65",
                }
            ]
        }
    )

    workbook = load_workbook(output_path)
    worksheet = workbook["C100"]

    assert worksheet.auto_filter.ref == "A1:H1"
    assert worksheet["E1"].value == "REG"

    assert worksheet["A1"].font.name == "Calibri"
    assert worksheet["A1"].font.sz == 10
    assert worksheet["A1"].font.bold is True
    assert worksheet["A2"].font.bold is False

    assert worksheet["A1"].alignment.horizontal == "center"
    assert worksheet["G2"].alignment.horizontal == "center"

    assert worksheet["A1"].number_format == "mm-dd-yy"
    assert worksheet["F2"].number_format == "mm-dd-yy"
    assert worksheet["G2"].number_format == "#,##0.00"
    assert worksheet["H2"].number_format == "@"

    assert abs(worksheet.column_dimensions["A"].width - 9.109375) < 0.1
    assert worksheet.column_dimensions["D"].width == 13.0
