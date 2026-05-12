import re
import logging
from datetime import datetime
from typing import Any, Set

logger = logging.getLogger(__name__)

# Prefixes that identify semantically numeric value fields
_NUMERIC_PREFIXES = ("VL_", "REC_", "SLD_", "QTD", "SD_")

# Column names that should always remain as strings even if they look numeric
_FORCED_STRING_FIELDS: Set[str] = {
    "CNPJ", "CNPJ.1", "CPF", "IE", "IE.1", "IM",
    "CEP", "FONE", "FAX", "COD_MUN", "COD_MUN.1",
    "COD_EST", "COD_PART", "COD_ITEM", "COD_BARRA",
    "COD_ANT_ITEM", "COD_NCM", "COD_LST", "COD_GEN",
    "COD_INF", "COD_CTA", "COD_CTA.1", "COD_CTA_REF",
    "COD_NAT", "COD_NAT_CC", "COD_CCUS", "COD_PAIS",
    "COD_ENQ", "COD_CONT", "COD_CRED", "COD_VER",
    "NUM_DOC", "NUM_ITEM", "NUM_REC_ANTERIOR",
    "SER", "SUB", "CHV_NFE", "CHV_NFSE", "CHV_CTE",
    "CHV_CTE_REF", "CHV_DOCe", "SUFRAMA", "SUFRAMA.1",
    "CNPJ_EST", "CNPJ_SUC", "CRC",
}


def _is_value_field(column_name: str) -> bool:
    """Checks if a column semantically represents a numeric value."""
    upper = column_name.upper()
    if any(upper.startswith(prefix) for prefix in _NUMERIC_PREFIXES):
        return True
    return False


def parse_sped_value(value: str, column_name: str = "") -> Any:
    """
    Converts SPED raw string values to appropriate Python types.

    Conversion rules:
    - Aliquot fields (ALIQ*): kept as-is (string with comma)
    - Forced-string fields (codes, IDs): always string
    - Decimal values with comma: float (only for VL_*, REC_*, etc.)
    - Date fields (DT_*) with 8 digits: datetime.date
    - Everything else: string (safe default)
    """
    if not value:
        return ""

    upper_col = column_name.upper()

    # 1. Aliquot fields — keep original format with comma
    if "ALIQ" in upper_col:
        return value

    # 2. Forced-string fields — never convert
    if column_name in _FORCED_STRING_FIELDS:
        return value

    # 3. Decimal values — only for semantic value fields
    if re.match(r'^-?\d+,\d+$', value):
        if _is_value_field(column_name):
            try:
                return float(value.replace(',', '.'))
            except ValueError:
                pass
        return value

    # 4. Date fields — 8-digit strings in DT_* columns
    if re.match(r'^\d{8}$', value) and "DT_" in upper_col:
        try:
            return datetime.strptime(value, '%d%m%Y').date()
        except ValueError:
            logger.warning(
                "Failed to parse date '%s' in column '%s'",
                value, column_name
            )

    # 5. Integer values — only for semantic value/quantity fields
    if value.isdigit() and _is_value_field(column_name):
        try:
            return int(value)
        except ValueError:
            pass

    # 6. Default: keep as string
    return value
