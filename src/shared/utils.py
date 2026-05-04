import re
from datetime import datetime
from typing import Any

def parse_sped_value(value: str, column_name: str = "") -> Any:
    """
    Tenta converter valores do SPED para tipos Python adequados.
    Se for uma alíquota, mantém como string com vírgula para paridade com o original.
    """
    if not value:
        return ""
    
    # Se a coluna for de alíquota, o original parece manter como string/vírgula
    if "ALIQ" in column_name.upper():
        return value

    # 1. Tentar converter para Float (ex: 1717,36 -> 1717.36)
    if re.match(r'^-?\d+,\d+$', value):
        try:
            return float(value.replace(',', '.'))
        except ValueError:
            pass
            
    # Caso especial: IE no original às vezes vira float (ex: 123.0)
    if column_name.upper() == "IE" or column_name.upper() == "IE.1":
        if value.isdigit():
            return float(value)

    # 2. Tentar converter para Data
    if re.match(r'^\d{8}$', value) and ("DT_" in column_name.upper() or "DATA" in column_name.upper()):
        try:
            return datetime.strptime(value, '%d%m%Y').date()
        except ValueError:
            pass

    # 3. Tentar converter para Inteiro
    if value.isdigit() and len(value) < 12: # Aumentei o limite para pegar IEs curtas
        try:
            return int(value)
        except ValueError:
            pass

    return value
