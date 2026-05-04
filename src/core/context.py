from typing import Dict, List, Optional
from src.core.models import SpedRecord

class ContextManager:
    """
    Gerencia a hierarquia completa de registros do SPED EFD Contribuições.
    """
    def __init__(self):
        self.context: Dict[str, SpedRecord] = {}
        
        # Hierarquia Completa Pai -> Filho
        self.hierarchy = {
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

    def update(self, record: SpedRecord):
        # Atualiza o contexto do registro atual
        self.context[record.reg] = record
        
        # Atribui o pai recursivamente para permitir navegação avô -> pai -> filho
        parent_reg = self.hierarchy.get(record.reg)
        if parent_reg:
            record.parent = self.context.get(parent_reg)
