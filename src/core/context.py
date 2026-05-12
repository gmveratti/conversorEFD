from typing import Dict, Optional

from src.core.models import SpedRecord


class SpedHierarchyTracker:
    """
    Tracks the full record hierarchy of a SPED EFD Contribuições file.

    As SPED records are processed sequentially, this class maintains a
    context of the most recent record for each register type, and assigns
    parent references based on the predefined hierarchy.
    """

    # Complete Parent -> Child hierarchy for EFD Contribuições
    _HIERARCHY: Dict[str, str] = {
        # Bloco 0
        '0001': '0000',
        '0100': '0001',
        '0110': '0001',
        '0111': '0110',
        '0140': '0001',
        '0150': '0140',
        '0190': '0140',
        '0200': '0140',
        '0400': '0140',
        '0450': '0140',
        '0500': '0001',

        # Bloco A
        'A001': '0000',
        'A010': 'A001',
        'A100': 'A010',
        'A170': 'A100',

        # Bloco C
        'C001': '0000',
        'C010': 'C001',
        'C100': 'C010',
        'C170': 'C100',
        'C175': 'C100',
        'C500': 'C010',
        'C501': 'C500',
        'C505': 'C500',

        # Bloco D
        'D001': '0000',
        'D010': 'D001',
        'D100': 'D010',
        'D101': 'D100',
        'D105': 'D100',

        # Bloco F
        'F001': '0000',
        'F010': 'F001',
        'F100': 'F010',

        # Bloco I
        'I001': '0000',

        # Bloco M
        'M001': '0000',
        'M100': 'M001',
        'M105': 'M100',
        'M200': 'M001',
        'M210': 'M200',
        'M400': 'M001',
        'M410': 'M400',
        'M500': 'M001',
        'M505': 'M500',
        'M600': 'M001',
        'M610': 'M600',
        'M800': 'M001',
        'M810': 'M800',

        # Bloco P
        'P001': '0000',

        # Bloco 1
        '1001': '0000',
        '1010': '1001',
        '1100': '1001',
        '1500': '1001',
    }

    def __init__(self):
        self._records: Dict[str, SpedRecord] = {}

    def update(self, record: SpedRecord) -> None:
        """Updates context with the current record and assigns parent reference."""
        self._records[record.reg] = record

        parent_reg = self._HIERARCHY.get(record.reg)
        if parent_reg:
            record.parent = self._records.get(parent_reg)

    def get_record(self, reg: str) -> Optional[SpedRecord]:
        """Returns the most recent record for a given register type."""
        return self._records.get(reg)
