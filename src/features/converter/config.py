from typing import Dict, List, NamedTuple, Optional


class FieldMapping(NamedTuple):
    source_reg: str
    field_index: int
    column_name: str


class SheetConfig:
    def __init__(self, name: str, main_reg: str):
        self.name = name
        self.main_reg = main_reg
        self.mappings: List[FieldMapping] = []

    def add(self, source_reg: str, field_index: int, column_name: str):
        self.mappings.append(FieldMapping(source_reg, field_index, column_name))

    def add_seq(self, source_reg: str, start_idx: int, columns: List[str]):
        for i, col in enumerate(columns):
            self.add(source_reg, start_idx + i, col)


class SheetRegistry:
    """Registry of all sheet configurations, indexed for fast lookup."""

    def __init__(self):
        self._configs: Dict[str, SheetConfig] = {}
        self._reg_index: Dict[str, List[str]] = {}

    def register(self, config: SheetConfig) -> None:
        self._configs[config.name] = config
        self._reg_index.setdefault(config.main_reg, []).append(config.name)

    def get(self, name: str) -> Optional[SheetConfig]:
        return self._configs.get(name)

    def get_by_reg(self, reg: str) -> List[SheetConfig]:
        """Returns all configs triggered by a given register type."""
        names = self._reg_index.get(reg, [])
        return [self._configs[n] for n in names]

    @property
    def all_configs(self) -> Dict[str, SheetConfig]:
        return dict(self._configs)

    @property
    def all_names(self) -> List[str]:
        return list(self._configs.keys())


# Module-level registry instance
REGISTRY = SheetRegistry()

def create_block_0():
    # 0000
    s = SheetConfig("0000", "0000")
    s.add_seq("0000", 1, ["REG", "COD_VER", "TIPO_ESCRIT", "IND_SIT_ESP", "NUM_REC_ANTERIOR", "DT_INI", "DT_FIN", "NOME", "CNPJ", "UF", "COD_MUN", "SUFRAMA", "IND_NAT_PJ", "IND_ATIV"])
    REGISTRY.register(s)

    # 0100
    s = SheetConfig("0100", "0100")
    s.add_seq("0001", 1, ["REG", "IND_MOV"])
    s.add_seq("0100", 1, ["REG.1", "NOME", "CPF", "CRC", "CNPJ", "CEP", "END", "NUM", "COMPL", "BAIRRO", "FONE", "FAX", "EMAIL", "COD_MUN"])
    REGISTRY.register(s)

    # 0111
    s = SheetConfig("0111", "0111")
    s.add_seq("0001", 1, ["REG", "IND_MOV"])
    s.add_seq("0110", 1, ["REG.1", "COD_INC_TRIB", "IND_APRO_CRED", "COD_TIPO_CONT", "IND_REG_CUM"])
    s.add_seq("0111", 1, ["REG.2", "REC_BRU_NCUM_TRIB_MI", "REC_BRU_NCUM_NT_MI", "REC_BRU_NCUM_EXP", "REC_BRU_CUM", "REC_BRU_TOTAL"])
    REGISTRY.register(s)

    # 0150
    s = SheetConfig("0150", "0150")
    s.add_seq("0001", 1, ["REG", "IND_MOV"])
    s.add_seq("0140", 1, ["REG.1", "COD_EST", "NOME", "CNPJ", "UF", "IE", "COD_MUN", "IM", "SUFRAMA"])
    s.add_seq("0150", 1, ["REG.2", "COD_PART", "NOME.1", "COD_PAIS", "CNPJ.1", "CPF", "IE.1", "COD_MUN.1", "SUFRAMA.1", "END", "NUM", "COMPL", "BAIRRO"])
    REGISTRY.register(s)

    # 0190
    s = SheetConfig("0190", "0190")
    s.add_seq("0001", 1, ["REG", "IND_MOV"])
    s.add_seq("0140", 1, ["REG.1", "COD_EST", "NOME", "CNPJ", "UF", "IE", "COD_MUN", "IM", "SUFRAMA"])
    s.add_seq("0190", 1, ["REG.2", "UNID", "DESCR"])
    REGISTRY.register(s)

    # 0200
    s = SheetConfig("0200", "0200")
    s.add_seq("0001", 1, ["REG", "IND_MOV"])
    s.add_seq("0140", 1, ["REG.1", "COD_EST", "NOME", "CNPJ", "UF", "IE", "COD_MUN", "IM", "SUFRAMA"])
    s.add_seq("0200", 1, ["REG.2", "COD_ITEM", "DESCR_ITEM", "COD_BARRA", "COD_ANT_ITEM", "UNID_INV", "TIPO_ITEM", "COD_NCM", "EX_IPI", "COD_GEN", "COD_LST", "ALIQ_ICMS"])
    REGISTRY.register(s)

    # 0400
    s = SheetConfig("0400", "0400")
    s.add_seq("0001", 1, ["REG", "IND_MOV"])
    s.add_seq("0140", 1, ["REG.1", "COD_EST", "NOME", "CNPJ", "UF", "IE", "COD_MUN", "IM", "SUFRAMA"])
    s.add_seq("0400", 1, ["REG.2", "COD_NAT", "DESCR_NAT"])
    REGISTRY.register(s)

    # 0450
    s = SheetConfig("0450", "0450")
    s.add_seq("0001", 1, ["REG", "IND_MOV"])
    s.add_seq("0140", 1, ["REG.1", "COD_EST", "NOME", "CNPJ", "UF", "IE", "COD_MUN", "IM", "SUFRAMA"])
    s.add_seq("0450", 1, ["REG.2", "COD_INF", "TXT"])
    REGISTRY.register(s)

    # 0500
    s = SheetConfig("0500", "0500")
    s.add_seq("0001", 1, ["REG", "IND_MOV"])
    s.add_seq("0500", 1, ["REG.1", "DT_ALT", "COD_NAT_CC", "IND_CTA", "NÍVEL", "COD_CTA", "NOME_CTA", "COD_CTA_REF", "CNPJ_EST"])
    REGISTRY.register(s)

    # 0900
    s = SheetConfig("0900", "0900")
    s.add_seq("0001", 1, ["REG", "IND_MOV"])
    s.add_seq("0900", 1, ["REG.1", "REC_TOTAL_BLOCO_A", "REC_NRB_BLOCO_A", "REC_TOTAL_BLOCO_C", "REC_NRB_BLOCO_C", "REC_TOTAL_BLOCO_D", "REC_NRB_BLOCO_D", "REC_TOTAL_BLOCO_F", "REC_NRB_BLOCO_F", "REC_TOTAL_BLOCO_I", "REC_NRB_BLOCO_I", "REC_TOTAL_BLOCO_1", "REC_NRB_BLOCO_1", "REC_TOTAL_PERIODO", "REC_TOTAL_NRB_PERÍODO"])
    REGISTRY.register(s)

def create_block_A():
    # A100
    s = SheetConfig("A100", "A100")
    s.add_seq("A001", 1, ["REG", "IND_MOV"])
    s.add_seq("A010", 1, ["REG.1", "CNPJ"])
    s.add_seq("A100", 1, ["REG.2", "IND_OPER", "IND_EMIT", "COD_PART", "COD_SIT", "SER", "SUB", "NUM_DOC", "CHV_NFSE", "DT_DOC", "DT_EXE_SERV", "VL_DOC", "IND_PGTO", "VL_DESC", "VL_BC_PIS", "VL_PIS", "VL_BC_COFINS", "VL_COFINS", "VL_PIS_RET", "VL_COFINS_RET", "VL_ISS"])
    REGISTRY.register(s)

    # A170
    s = SheetConfig("A170", "A170")
    s.add_seq("A001", 1, ["REG", "IND_MOV"])
    s.add_seq("A010", 1, ["REG.1", "CNPJ"])
    s.add_seq("A100", 1, ["REG.2", "IND_OPER", "IND_EMIT", "COD_PART", "COD_SIT", "SER", "SUB", "NUM_DOC", "CHV_NFSE", "DT_DOC", "DT_EXE_SERV", "VL_DOC", "IND_PGTO", "VL_DESC", "VL_BC_PIS", "VL_PIS", "VL_BC_COFINS", "VL_COFINS", "VL_PIS_RET", "VL_COFINS_RET", "VL_ISS"])
    s.add_seq("A170", 1, ["REG.3", "NUM_ITEM", "COD_ITEM", "DESCR_COMPL", "VL_ITEM", "VL_DESC.1", "NAT_BC_CRED", "IND_ORIG_CRED", "CST_PIS", "VL_BC_PIS.1", "ALIQ_PIS", "VL_PIS.1", "CST_COFINS", "VL_BC_COFINS.1", "ALIQ_COFINS", "VL_COFINS.1", "COD_CTA", "COD_CCUS"])
    REGISTRY.register(s)

def create_block_C():
    # C100
    s = SheetConfig("C100", "C100")
    s.add_seq("C001", 1, ["REG", "IND_MOV"])
    s.add_seq("C010", 1, ["REG.1", "CNPJ", "IND_ESCRIT"])
    s.add_seq("C100", 1, ["REG.2", "IND_OPER", "IND_EMIT", "COD_PART", "COD_MOD", "COD_SIT", "SER", "NUM_DOC", "CHV_NFE", "DT_DOC", "DT_E_S", "VL_DOC", "IND_PGTO", "VL_DESC", "VL_ABAT_NT", "VL_MERC", "IND_FRT", "VL_FRT", "VL_SEG", "VL_OUT_DA", "VL_BC_ICMS", "VL_ICMS", "VL_BC_ICMS_ST", "VL_ICMS_ST", "VL_IPI", "VL_PIS", "VL_COFINS", "VL_PIS_ST", "VL_COFINS_ST"])
    REGISTRY.register(s)

    # C110
    s = SheetConfig("C110", "C110")
    s.add_seq("C001", 1, ["REG", "IND_MOV"])
    s.add_seq("C010", 1, ["REG.1", "CNPJ", "IND_ESCRIT"])
    s.add_seq("C100", 1, ["REG.2", "IND_OPER", "IND_EMIT", "COD_PART", "COD_MOD", "COD_SIT", "SER", "NUM_DOC", "CHV_NFE", "DT_DOC", "DT_E_S", "VL_DOC", "IND_PGTO", "VL_DESC", "VL_ABAT_NT", "VL_MERC", "IND_FRT", "VL_FRT", "VL_SEG", "VL_OUT_DA", "VL_BC_ICMS", "VL_ICMS", "VL_BC_ICMS_ST", "VL_ICMS_ST", "VL_IPI", "VL_PIS", "VL_COFINS", "VL_PIS_ST", "VL_COFINS_ST"])
    s.add_seq("C110", 1, ["REG.3", "COD_INF", "TXT_COMPL"])
    REGISTRY.register(s)

    # C170
    s = SheetConfig("C170", "C170")
    s.add_seq("C001", 1, ["REG", "IND_MOV"])
    s.add_seq("C010", 1, ["REG.1", "CNPJ", "IND_ESCRIT"])
    s.add_seq("C100", 1, ["REG.2", "IND_OPER", "IND_EMIT", "COD_PART", "COD_MOD", "COD_SIT", "SER", "NUM_DOC", "CHV_NFE", "DT_DOC", "DT_E_S", "VL_DOC", "IND_PGTO", "VL_DESC", "VL_ABAT_NT", "VL_MERC", "IND_FRT", "VL_FRT", "VL_SEG", "VL_OUT_DA", "VL_BC_ICMS", "VL_ICMS", "VL_BC_ICMS_ST", "VL_ICMS_ST", "VL_IPI", "VL_PIS", "VL_COFINS", "VL_PIS_ST", "VL_COFINS_ST"])
    s.add_seq("C170", 1, ["REG.3", "NUM_ITEM", "COD_ITEM", "DESCR_COMPL", "QTD", "UNID", "VL_ITEM", "VL_DESC.1", "IND_MOV.1", "CST_ICMS", "CFOP", "COD_NAT", "VL_BC_ICMS.1", "ALIQ_ICMS", "VL_ICMS.1", "VL_BC_ICMS_ST.1", "ALIQ_ST", "VL_ICMS_ST.1", "IND_APUR", "CST_IPI", "COD_ENQ", "VL_BC_IPI", "ALIQ_IPI", "VL_IPI.1", "CST_PIS", "VL_BC_PIS", "ALIQ_PIS", "QUANT_BC_PIS", "ALIQ_PIS_QUANT", "VL_PIS.1", "CST_COFINS", "VL_BC_COFINS", "ALIQ_COFINS", "QUANT_BC_COFINS", "ALIQ_COFINS_QUANT", "VL_COFINS.1", "COD_CTA"])
    REGISTRY.register(s)

    # C175
    s = SheetConfig("C175", "C175")
    s.add_seq("C001", 1, ["REG", "IND_MOV"])
    s.add_seq("C010", 1, ["REG.1", "CNPJ", "IND_ESCRIT"])
    s.add_seq("C100", 1, ["REG.2", "IND_OPER", "IND_EMIT", "COD_PART", "COD_MOD", "COD_SIT", "SER", "NUM_DOC", "CHV_NFE", "DT_DOC", "DT_E_S", "VL_DOC", "IND_PGTO", "VL_DESC", "VL_ABAT_NT", "VL_MERC", "IND_FRT", "VL_FRT", "VL_SEG", "VL_OUT_DA", "VL_BC_ICMS", "VL_ICMS", "VL_BC_ICMS_ST", "VL_ICMS_ST", "VL_IPI", "VL_PIS", "VL_COFINS", "VL_PIS_ST", "VL_COFINS_ST"])
    s.add_seq("C175", 1, ["REG.3", "CFOP", "VL_OPR", "VL_DESC.1", "CST_PIS", "VL_BC_PIS", "ALIQ_PIS", "QUANT_BC_PIS", "ALIQ_PIS_QUANT", "VL_PIS.1", "CST_COFINS", "VL_BC_COFINS", "ALIQ_COFINS", "QUANT_BC_COFINS", "ALIQ_COFINS_QUANT", "VL_COFINS.1", "COD_CTA", "INFO_COMPL"])
    REGISTRY.register(s)

    # C501
    s = SheetConfig("C501", "C501")
    s.add_seq("C001", 1, ["REG", "IND_MOV"])
    s.add_seq("C010", 1, ["REG.1", "CNPJ", "IND_ESCRIT"])
    s.add_seq("C500", 1, ["REG.2", "COD_PART", "COD_MOD", "COD_SIT", "SER", "SUB", "NUM_DOC", "DT_DOC", "DT_ENT", "VL_DOC", "VL_ICMS", "COD_INF", "VL_PIS", "VL_COFINS", "CHV_DOCe"])
    s.add_seq("C501", 1, ["REG.3", "CST_PIS", "VL_ITEM", "NAT_BC_CRED", "VL_BC_PIS", "ALIQ_PIS", "VL_PIS.1", "COD_CTA"])
    REGISTRY.register(s)

    # C505
    s = SheetConfig("C505", "C505")
    s.add_seq("C001", 1, ["REG", "IND_MOV"])
    s.add_seq("C010", 1, ["REG.1", "CNPJ", "IND_ESCRIT"])
    s.add_seq("C500", 1, ["REG.2", "COD_PART", "COD_MOD", "COD_SIT", "SER", "SUB", "NUM_DOC", "DT_DOC", "DT_ENT", "VL_DOC", "VL_ICMS", "COD_INF", "VL_PIS", "VL_COFINS", "CHV_DOCe"])
    s.add_seq("C505", 1, ["REG.3", "CST_COFINS", "VL_ITEM", "NAT_BC_CRED", "VL_BC_COFINS", "ALIQ_COFINS", "VL_COFINS.1", "COD_CTA"])
    REGISTRY.register(s)

def create_block_D():
    # D100
    s = SheetConfig("D100", "D100")
    s.add_seq("D001", 1, ["REG", "IND_MOV"])
    s.add_seq("D010", 1, ["REG.1", "CNPJ"])
    s.add_seq("D100", 1, ["REG.2", "IND_OPER", "IND_EMIT", "COD_PART", "COD_MOD", "COD_SIT", "SER", "SUB", "NUM_DOC", "CHV_CTE", "DT_DOC", "DT_A_P", "TP_CT-E", "CHV_CTE_REF", "VL_DOC", "VL_DESC", "IND_FRT", "VL_SERV", "VL_BC_ICMS", "VL_ICMS", "VL_NT", "COD_INF", "COD_CTA"])
    REGISTRY.register(s)

    # D101
    s = SheetConfig("D101", "D101")
    s.add_seq("D001", 1, ["REG", "IND_MOV"])
    s.add_seq("D010", 1, ["REG.1", "CNPJ"])
    s.add_seq("D100", 1, ["REG.2", "IND_OPER", "IND_EMIT", "COD_PART", "COD_MOD", "COD_SIT", "SER", "SUB", "NUM_DOC", "CHV_CTE", "DT_DOC", "DT_A_P", "TP_CT-E", "CHV_CTE_REF", "VL_DOC", "VL_DESC", "IND_FRT", "VL_SERV", "VL_BC_ICMS", "VL_ICMS", "VL_NT", "COD_INF", "COD_CTA"])
    s.add_seq("D101", 1, ["REG.3", "IND_NAT_FRT", "VL_ITEM", "CST_PIS", "NAT_BC_CRED", "VL_BC_PIS", "ALIQ_PIS", "VL_PIS", "COD_CTA.1"])
    REGISTRY.register(s)

    # D105
    s = SheetConfig("D105", "D105")
    s.add_seq("D001", 1, ["REG", "IND_MOV"])
    s.add_seq("D010", 1, ["REG.1", "CNPJ"])
    s.add_seq("D100", 1, ["REG.2", "IND_OPER", "IND_EMIT", "COD_PART", "COD_MOD", "COD_SIT", "SER", "SUB", "NUM_DOC", "CHV_CTE", "DT_DOC", "DT_A_P", "TP_CT-E", "CHV_CTE_REF", "VL_DOC", "VL_DESC", "IND_FRT", "VL_SERV", "VL_BC_ICMS", "VL_ICMS", "VL_NT", "COD_INF", "COD_CTA"])
    s.add_seq("D105", 1, ["REG.3", "IND_NAT_FRT", "VL_ITEM", "CST_COFINS", "NAT_BC_CRED", "VL_BC_COFINS", "ALIQ_COFINS", "VL_COFINS", "COD_CTA.1"])
    REGISTRY.register(s)

def create_block_F():
    # F100
    s = SheetConfig("F100", "F100")
    s.add_seq("F001", 1, ["REG", "IND_MOV"])
    s.add_seq("F010", 1, ["REG.1", "CNPJ"])
    s.add_seq("F100", 1, ["REG.2", "IND_OPER", "COD_PART", "COD_ITEM", "DT_OPER", "VL_OPER", "CST_PIS", "VL_BC_PIS", "ALIQ_PIS", "VL_PIS", "CST_COFINS", "VL_BC_COFINS", "ALIQ_COFINS", "VL_COFINS", "NAT_BC_CRED", "IND_ORIG_CRED", "COD_CTA", "COD_CCUS", "DESC_DOC_OPER"])
    REGISTRY.register(s)

    # F600
    s = SheetConfig("F600", "F600")
    s.add_seq("F001", 1, ["REG", "IND_MOV"])
    s.add_seq("F010", 1, ["REG.1", "CNPJ"])
    s.add_seq("F600", 1, ["REG.2", "IND_NAT_RET", "DT_RET", "VL_BC_RET", "VL_RET", "COD_REC", "IND_NAT_REC", "CNPJ.1", "VL_RET_PIS", "VL_RET_COFINS", "IND_DEC"])
    REGISTRY.register(s)

def create_blocks_I_M_P_1():
    # I001
    s = SheetConfig("I001", "I001")
    s.add_seq("I001", 1, ["REG", "IND_MOV"])
    REGISTRY.register(s)

    # M105
    s = SheetConfig("M105", "M105")
    s.add_seq("M001", 1, ["REG", "IND_MOV"])
    s.add_seq("M100", 1, ["REG.1", "COD_CRED", "IND_CRED_ORI", "VL_BC_PIS", "ALIQ_PIS", "QUANT_BC_PIS", "ALIQ_PIS_QUANT", "VL_CRED", "VL_AJUS_ACRES", "VL_AJUS_REDUC", "VL_CRED_DIF", "VL_CRED_DISP", "IND_DESC_CRED", "VL_CRED_DESC", "SLD_CRED"])
    s.add_seq("M105", 1, ["REG.2", "NAT_BC_CRED", "CST_PIS", "VL_BC_PIS_TOT", "VL_BC_PIS_CUM", "VL_BC_PIS_NC", "VL_BC_PIS.1", "QUANT_BC_PIS_TOT", "QUANT_BC_PIS.1", "DESC_CRED"])
    REGISTRY.register(s)

    # M205
    s = SheetConfig("M205", "M205")
    s.add_seq("M001", 1, ["REG", "IND_MOV"])
    s.add_seq("M200", 1, ["REG.1", "VL_TOT_CONT_NC_PER", "VL_TOT_CRED_DESC", "VL_TOT_CRED_DESC_ANT", "VL_TOT_CONT_NC_DEV", "VL_RET_NC", "VL_OUT_DED_NC", "VL_CONT_NC_REC", "VL_TOT_CONT_CUM_PER", "VL_RET_CUM", "VL_OUT_DED_CUM", "VL_CONT_CUM_REC", "VL_TOT_CONT_REC"])
    s.add_seq("M205", 1, ["REG.2", "NUM_CAMPO", "COD_REC", "VL_DEBITO"])
    REGISTRY.register(s)

    # M210
    s = SheetConfig("M210", "M210")
    s.add_seq("M001", 1, ["REG", "IND_MOV"])
    s.add_seq("M200", 1, ["REG.1", "VL_TOT_CONT_NC_PER", "VL_TOT_CRED_DESC", "VL_TOT_CRED_DESC_ANT", "VL_TOT_CONT_NC_DEV", "VL_RET_NC", "VL_OUT_DED_NC", "VL_CONT_NC_REC", "VL_TOT_CONT_CUM_PER", "VL_RET_CUM", "VL_OUT_DED_CUM", "VL_CONT_CUM_REC", "VL_TOT_CONT_REC"])
    s.add_seq("M210", 1, ["REG.2", "COD_CONT", "VL_REC_BRT", "VL_BC_CONT", "VL_AJUS_ACRES_BC_PIS", "VL_AJUS_REDUC_BC_PIS", "VL_BC_CONT_AJUS", "ALIQ_PIS", "QUANT_BC_PIS", "ALIQ_PIS_QUANT", "VL_CONT_APUR", "VL_AJUS_ACRES", "VL_AJUS_REDUC", "VL_CONT_DIFER", "VL_CONT_DIFER_ANT", "VL_CONT_PER"])
    REGISTRY.register(s)

    # M410
    s = SheetConfig("M410", "M410")
    s.add_seq("M001", 1, ["REG", "IND_MOV"])
    s.add_seq("M400", 1, ["REG.1", "CST_PIS", "VL_TOT_REC", "COD_CTA", "DESC_COMPL"])
    s.add_seq("M410", 1, ["REG.2", "NAT_REC", "VL_REC", "COD_CTA.1", "DESC_COMPL.1"])
    REGISTRY.register(s)

    # M505
    s = SheetConfig("M505", "M505")
    s.add_seq("M001", 1, ["REG", "IND_MOV"])
    s.add_seq("M500", 1, ["REG.1", "COD_CRED", "IND_CRED_ORI", "VL_BC_COFINS", "ALIQ_COFINS", "QUANT_BC_COFINS", "ALIQ_COFINS_QUANT", "VL_CRED", "VL_AJUS_ACRES", "VL_AJUS_REDUC", "VL_CRED_DIF", "VL_CRED_DISP", "IND_DESC_CRED", "VL_CRED_DESC", "SLD_CRED"])
    s.add_seq("M505", 1, ["REG.2", "NAT_BC_CRED", "CST_COFINS", "VL_BC_COFINS_TOT", "VL_BC_COFINS_CUM", "VL_BC_COFINS_NC", "VL_BC_COFINS.1", "QUANT_BC_COFINS_TOT", "QUANT_BC_COFINS.1", "DESC_CRED"])
    REGISTRY.register(s)

    # M605
    s = SheetConfig("M605", "M605")
    s.add_seq("M001", 1, ["REG", "IND_MOV"])
    s.add_seq("M600", 1, ["REG.1", "VL_TOT_CONT_NC_PER", "VL_TOT_CRED_DESC", "VL_TOT_CRED_DESC_ANT", "VL_TOT_CONT_NC_DEV", "VL_RET_NC", "VL_OUT_DED_NC", "VL_CONT_NC_REC", "VL_TOT_CONT_CUM_PER", "VL_RET_CUM", "VL_OUT_DED_CUM", "VL_CONT_CUM_REC", "VL_TOT_CONT_REC"])
    s.add_seq("M605", 1, ["REG.2", "NUM_CAMPO", "COD_REC", "VL_DEBITO"])
    REGISTRY.register(s)

    # M610
    s = SheetConfig("M610", "M610")
    s.add_seq("M001", 1, ["REG", "IND_MOV"])
    s.add_seq("M600", 1, ["REG.1", "VL_TOT_CONT_NC_PER", "VL_TOT_CRED_DESC", "VL_TOT_CRED_DESC_ANT", "VL_TOT_CONT_NC_DEV", "VL_RET_NC", "VL_OUT_DED_NC", "VL_CONT_NC_REC", "VL_TOT_CONT_CUM_PER", "VL_RET_CUM", "VL_OUT_DED_CUM", "VL_CONT_CUM_REC", "VL_TOT_CONT_REC"])
    s.add_seq("M610", 1, ["REG.2", "COD_CONT", "VL_REC_BRT", "VL_BC_CONT", "VL_AJUS_ACRES_BC_COFINS", "VL_AJUS_REDUC_BC_COFINS", "VL_BC_CONT_AJUS", "ALIQ_COFINS", "QUANT_BC_COFINS", "ALIQ_COFINS_QUANT", "VL_CONT_APUR", "VL_AJUS_ACRES", "VL_AJUS_REDUC", "VL_CONT_DIFER", "VL_CONT_DIFER_ANT", "VL_CONT_PER"])
    REGISTRY.register(s)

    # M810
    s = SheetConfig("M810", "M810")
    s.add_seq("M001", 1, ["REG", "IND_MOV"])
    s.add_seq("M800", 1, ["REG.1", "CST_COFINS", "VL_TOT_REC", "COD_CTA", "DESC_COMPL"])
    s.add_seq("M810", 1, ["REG.2", "NAT_REC", "VL_REC", "COD_CTA.1", "DESC_COMPL.1"])
    REGISTRY.register(s)

    # P001
    s = SheetConfig("P001", "P001")
    s.add_seq("P001", 1, ["REG", "IND_MOV"])
    REGISTRY.register(s)

    # 1001
    s = SheetConfig("1001", "1001")
    s.add_seq("1001", 1, ["REG", "IND_MOV"])
    REGISTRY.register(s)

    # 1100
    s = SheetConfig("1100", "1100")
    s.add_seq("1001", 1, ["REG", "IND_MOV"])
    s.add_seq("1100", 1, ["REG.1", "PER_APU_CRED", "ORIG_CRED", "CNPJ_SUC", "COD_CRED", "VL_CRED_APU", "VL_CRED_EXT_APU", "VL_TOT_CRED_APU", "VL_CRED_DESC_PA_ANT", "VL_CRED_PER_PA_ANT", "VL_CRED_DCOMP_PA_ANT", "SD_CRED_DISP_EFD", "VL_CRED_DESC_EFD", "VL_CRED_PER_EFD", "VL_CRED_DCOMP_EFD", "VL_CRED_TRANS", "VL_CRED_OUT", "SLD_CRED_FIM"])
    REGISTRY.register(s)

    # 1500
    s = SheetConfig("1500", "1500")
    s.add_seq("1001", 1, ["REG", "IND_MOV"])
    s.add_seq("1500", 1, ["REG.1", "PER_APU_CRED", "ORIG_CRED", "CNPJ_SUC", "COD_CRED", "VL_CRED_APU", "VL_CRED_EXT_APU", "VL_TOT_CRED_APU", "VL_CRED_DESC_PA_ANT", "VL_CRED_PER_PA_ANT", "VL_CRED_DCOMP_PA_ANT", "SD_CRED_DISP_EFD", "VL_CRED_DESC_EFD", "VL_CRED_PER_EFD", "VL_CRED_DCOMP_EFD", "VL_CRED_TRANS", "VL_CRED_OUT", "SLD_CRED_FIM"])
    REGISTRY.register(s)

    # 1300
    s = SheetConfig("1300", "1300")
    s.add_seq("1001", 1, ["REG", "IND_MOV"])
    s.add_seq("1300", 1, ["REG.1", "IND_NAT_RET", "PR_REC_RET", "VL_RET_APU", "VL_RET_DED", "VL_RET_PER", "VL_RET_DCOMP", "SLD_RET"])
    REGISTRY.register(s)

    # 1700
    s = SheetConfig("1700", "1700")
    s.add_seq("1001", 1, ["REG", "IND_MOV"])
    s.add_seq("1700", 1, ["REG.1", "IND_NAT_RET", "PR_REC_RET", "VL_RET_APU", "VL_RET_DED", "VL_RET_PER", "VL_RET_DCOMP", "SLD_RET"])
    REGISTRY.register(s)

# Inicializa todos os blocos
create_block_0()
create_block_A()
create_block_C()
create_block_D()
create_block_F()
create_blocks_I_M_P_1()
