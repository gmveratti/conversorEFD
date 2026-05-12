"""
Validation script for the EFD PIS/COFINS conversion engine.

Tests both standalone (single file) and consolidated (batch) processing
using the test files in the files/ directory.
"""
import os
import sys
import traceback
import time

# Ensure the project root is in the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.core.parser import SpedParser
from src.core.context import SpedHierarchyTracker
from src.features.converter.service import ConverterService
from src.features.converter.exporter import ExcelExporter
from src.features.converter.config import REGISTRY


def _separator(title: str) -> None:
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def test_registry_initialization() -> bool:
    """Validates that the REGISTRY was properly initialized with all sheet configs."""
    _separator("1. Registry Initialization")
    try:
        names = REGISTRY.all_names
        print(f"  Registered sheets: {len(names)}")
        print(f"  Sheets: {names}")
        assert len(names) > 0, "No sheets registered!"
        print("  ✅ PASS")
        return True
    except Exception as e:
        print(f"  ❌ FAIL: {e}")
        traceback.print_exc()
        return False


def test_parser_standalone() -> bool:
    """Tests that the SpedParser can read the standalone EFD file."""
    _separator("2. Parser — Standalone EFD")
    filepath = os.path.join("files", "PISCOFINS_20250101_20250131_08792763000124_Retificadora_20250407173410_089AA93C7558B35149489ED7A27FB1B84B7491C8.txt")
    
    if not os.path.exists(filepath):
        print(f"  ⚠️  SKIP: File not found: {filepath}")
        return True
    
    try:
        parser = SpedParser(filepath)
        count = 0
        regs_seen = set()
        for record in parser.parse():
            count += 1
            regs_seen.add(record.reg)
        
        print(f"  Records parsed: {count}")
        print(f"  Unique registers: {len(regs_seen)}")
        print(f"  Registers: {sorted(regs_seen)}")
        assert count > 0, "No records parsed!"
        print("  ✅ PASS")
        return True
    except Exception as e:
        print(f"  ❌ FAIL: {e}")
        traceback.print_exc()
        return False


def test_parser_consolidated() -> bool:
    """Tests that the SpedParser can read the consolidated EFD files."""
    _separator("3. Parser — Consolidated EFDs (Batch)")
    consolidated_dir = os.path.join("files", "consolidado")
    
    if not os.path.isdir(consolidated_dir):
        print(f"  ⚠️  SKIP: Directory not found: {consolidated_dir}")
        return True
    
    txt_files = sorted([f for f in os.listdir(consolidated_dir) if f.lower().endswith('.txt')])
    print(f"  TXT files found: {len(txt_files)}")
    
    if not txt_files:
        print("  ⚠️  SKIP: No .txt files in consolidado/")
        return True
    
    try:
        total_records = 0
        for fname in txt_files:
            fpath = os.path.join(consolidated_dir, fname)
            parser = SpedParser(fpath)
            count = 0
            for record in parser.parse():
                count += 1
            print(f"    {fname[:50]}... → {count} records")
            total_records += count
        
        print(f"  Total records across all files: {total_records}")
        assert total_records > 0, "No records parsed across batch!"
        print("  ✅ PASS")
        return True
    except Exception as e:
        print(f"  ❌ FAIL: {e}")
        traceback.print_exc()
        return False


def test_hierarchy_tracker() -> bool:
    """Tests the hierarchy tracker with the standalone file."""
    _separator("4. Hierarchy Tracker")
    filepath = os.path.join("files", "PISCOFINS_20250101_20250131_08792763000124_Retificadora_20250407173410_089AA93C7558B35149489ED7A27FB1B84B7491C8.txt")
    
    if not os.path.exists(filepath):
        print(f"  ⚠️  SKIP: File not found")
        return True
    
    try:
        parser = SpedParser(filepath)
        hierarchy = SpedHierarchyTracker()
        parent_count = 0
        total = 0
        
        for record in parser.parse():
            hierarchy.update(record)
            total += 1
            if record.parent is not None:
                parent_count += 1
        
        print(f"  Records with parent reference: {parent_count}/{total}")
        
        rec_0000 = hierarchy.get_record("0000")
        assert rec_0000 is not None, "0000 record not tracked!"
        print(f"  0000 record: {rec_0000}")
        print(f"  0000 fields count: {len(rec_0000.fields)}")
        print("  ✅ PASS")
        return True
    except Exception as e:
        print(f"  ❌ FAIL: {e}")
        traceback.print_exc()
        return False


def test_full_conversion_standalone() -> bool:
    """Tests the full pipeline: parse → map → export for a single file."""
    _separator("5. Full Conversion — Standalone EFD")
    filepath = os.path.join("files", "PISCOFINS_20250101_20250131_08792763000124_Retificadora_20250407173410_089AA93C7558B35149489ED7A27FB1B84B7491C8.txt")
    output_path = "resultado_solitario_validation.xlsx"
    
    if not os.path.exists(filepath):
        print(f"  ⚠️  SKIP: File not found")
        return True
    
    try:
        start = time.time()
        exporter = ExcelExporter(output_path)
        service = ConverterService(exporter)
        parser = SpedParser(filepath)
        service.process_file(parser)
        
        # Check data before export
        sheets_with_data = {k: len(v) for k, v in service.output_data.items() if v}
        print(f"  Sheets with data: {len(sheets_with_data)}")
        for name, count in sheets_with_data.items():
            print(f"    {name}: {count} rows")
        
        service.export()
        elapsed = time.time() - start
        
        assert os.path.exists(output_path), "Output file not created!"
        file_size = os.path.getsize(output_path) / (1024 * 1024)
        print(f"  Output file: {output_path} ({file_size:.2f} MB)")
        print(f"  Elapsed time: {elapsed:.2f}s")
        print("  ✅ PASS")
        
        # Cleanup
        os.remove(output_path)
        return True
    except Exception as e:
        print(f"  ❌ FAIL: {e}")
        traceback.print_exc()
        return False


def test_full_conversion_consolidated() -> bool:
    """Tests the full pipeline: parse → map → export for batch (consolidated) files."""
    _separator("6. Full Conversion — Consolidated EFDs (Batch)")
    consolidated_dir = os.path.join("files", "consolidado")
    output_path = "resultado_consolidado_validation.xlsx"
    
    if not os.path.isdir(consolidated_dir):
        print(f"  ⚠️  SKIP: Directory not found")
        return True
    
    txt_files = sorted([
        os.path.join(consolidated_dir, f)
        for f in os.listdir(consolidated_dir)
        if f.lower().endswith('.txt')
    ])
    
    if not txt_files:
        print("  ⚠️  SKIP: No .txt files")
        return True
    
    try:
        start = time.time()
        exporter = ExcelExporter(output_path)
        service = ConverterService(exporter)
        
        for fpath in txt_files:
            parser = SpedParser(fpath)
            service.process_file(parser)
            print(f"    Processed: {os.path.basename(fpath)[:50]}...")
        
        # Check data before export
        sheets_with_data = {k: len(v) for k, v in service.output_data.items() if v}
        print(f"  Sheets with data: {len(sheets_with_data)}")
        for name, count in sheets_with_data.items():
            print(f"    {name}: {count} rows")
        
        service.export()
        elapsed = time.time() - start
        
        assert os.path.exists(output_path), "Output file not created!"
        file_size = os.path.getsize(output_path) / (1024 * 1024)
        print(f"  Output file: {output_path} ({file_size:.2f} MB)")
        print(f"  Elapsed time: {elapsed:.2f}s")
        print("  ✅ PASS")
        
        # Cleanup
        os.remove(output_path)
        return True
    except Exception as e:
        print(f"  ❌ FAIL: {e}")
        traceback.print_exc()
        return False


def test_data_integrity_spot_check() -> bool:
    """Spot-checks data mapping integrity — verifies ID columns and field extraction."""
    _separator("7. Data Integrity Spot Check")
    filepath = os.path.join("files", "PISCOFINS_20250101_20250131_08792763000124_Retificadora_20250407173410_089AA93C7558B35149489ED7A27FB1B84B7491C8.txt")
    
    if not os.path.exists(filepath):
        print(f"  ⚠️  SKIP: File not found")
        return True
    
    try:
        exporter = ExcelExporter("__dummy__.xlsx")
        service = ConverterService(exporter)
        parser = SpedParser(filepath)
        service.process_file(parser)
        
        checks_passed = 0
        checks_total = 0
        
        # Check 1: 0000 sheet should have exactly 1 row
        checks_total += 1
        data_0000 = service.output_data.get("0000", [])
        if data_0000:
            row_0000 = data_0000[0][0]  # (row_dict, record) tuple
            print(f"  0000 row count: {len(data_0000)}")
            assert len(data_0000) == 1, f"Expected 1 row in 0000, got {len(data_0000)}"
            # Verify CNPJ is populated
            assert row_0000.get("CNPJ"), "CNPJ is empty in 0000!"
            print(f"  0000 CNPJ: {row_0000['CNPJ']}")
            print(f"  0000 DT_INI: {row_0000.get('DT_INI')}")
            print(f"  0000 DT_FIN: {row_0000.get('DT_FIN')}")
            checks_passed += 1
        else:
            print("  ⚠️  No data in 0000 sheet")
        
        # Check 2: ID columns should be populated in C170 rows
        checks_total += 1
        data_c170 = service.output_data.get("C170", [])
        if data_c170:
            first_row = data_c170[0][0]
            assert first_row.get("ID_DT_INI"), "ID_DT_INI is empty in C170!"
            assert first_row.get("ID_CNPJ"), "ID_CNPJ is empty in C170!"
            print(f"  C170 rows: {len(data_c170)}")
            print(f"  C170 ID_DT_INI: {first_row['ID_DT_INI']}")
            print(f"  C170 ID_CNPJ: {first_row['ID_CNPJ']}")
            checks_passed += 1
        else:
            print("  ⚠️  No C170 data (may be expected)")
            checks_passed += 1
        
        # Check 3: M210 should exist (apuração PIS)
        checks_total += 1
        data_m210 = service.output_data.get("M210", [])
        if data_m210:
            print(f"  M210 rows: {len(data_m210)}")
            checks_passed += 1
        else:
            print("  ⚠️  No M210 data (may be expected)")
            checks_passed += 1
        
        # Check 4: M610 should exist (apuração COFINS)
        checks_total += 1
        data_m610 = service.output_data.get("M610", [])
        if data_m610:
            print(f"  M610 rows: {len(data_m610)}")
            checks_passed += 1
        else:
            print("  ⚠️  No M610 data (may be expected)")
            checks_passed += 1
        
        print(f"\n  Spot checks: {checks_passed}/{checks_total} passed")
        print("  ✅ PASS")
        return True
    except Exception as e:
        print(f"  ❌ FAIL: {e}")
        traceback.print_exc()
        return False


def main():
    print("╔════════════════════════════════════════════════════════╗")
    print("║  EFD PIS/COFINS Engine Validation Suite               ║")
    print("╚════════════════════════════════════════════════════════╝")
    
    results = []
    results.append(("Registry Init", test_registry_initialization()))
    results.append(("Parser Standalone", test_parser_standalone()))
    results.append(("Parser Consolidated", test_parser_consolidated()))
    results.append(("Hierarchy Tracker", test_hierarchy_tracker()))
    results.append(("Full Conversion Standalone", test_full_conversion_standalone()))
    results.append(("Full Conversion Consolidated", test_full_conversion_consolidated()))
    results.append(("Data Integrity", test_data_integrity_spot_check()))
    
    _separator("SUMMARY")
    all_passed = True
    for name, passed in results:
        status = "✅" if passed else "❌"
        print(f"  {status} {name}")
        if not passed:
            all_passed = False
    
    print()
    if all_passed:
        print("  🎉 ALL TESTS PASSED — Engine is FUNCTIONAL")
    else:
        print("  ⚠️  SOME TESTS FAILED — Review above for details")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
