# Engine de Conversão e Consolidação EFD PIS/COFINS

## 1. Visão Geral (Overview)
O conversor **EFD PIS/COFINS** foi projetado para ler, extrair, tabular e consolidar múltiplos arquivos fiscais SPED (`.txt`) em um único arquivo de saída no formato Excel (`.xlsx`), em total paridade com os layouts consolidados padronizados pelo time de contabilidade/auditoria.

O grande objetivo arquitetural é **remover a necessidade de processos manuais de cópia/cola** entre arquivos de meses distintos, além de garantir que cada registro receba contexto rastreável (ID de consolidação) sem poluir ou quebrar a hierarquia dos blocos do SPED.

---

## 2. Arquitetura e Fluxo de Dados (Data Flow)

O sistema segue um fluxo linear e otimizado com complexidade estrutural focada em extração sob demanda (O(1) para lookups de layout).

1. **Input (CLI / main.py)**
   - O usuário informa uma pasta (ex: `files/consolidado/`) ou um arquivo específico via CLI.
   - O sistema detecta se é modo Batch (múltiplos arquivos) ou Arquivo Único.
   - Argumentos suportados: `-o/--output` (caminho de saída, default: `resultado_conversao.xlsx`) e `-v/--verbose` (ativa logs DEBUG).

2. **Parsing e Tracking Hierárquico (`parser.py`, `models.py` e `context.py`)**
   - O SPED é um arquivo estruturado onde os registros possuem dependência de estado (Ex: o Item `C170` pertence à Nota `C100`).
   - O `SpedParser` utiliza o padrão *Generator* (`yield`) para iterar pelas linhas sem carregar o arquivo inteiro na RAM.
   - Cada linha é representada pelo `SpedRecord` (dataclass em `models.py`), que armazena: tipo do registro (`reg`), campos crus (`fields`), número da linha, referência ao pai (`parent`) e flag de exportação de filhos (`has_exported_children`).
   - O `SpedHierarchyTracker` age como uma "memória viva" (*State Machine*) com um dicionário de hierarquia completo mapeando 45+ relações pai/filho entre blocos (0, A, C, D, F, I, M, P, 1).
   - Quando ele lê um `C100`, ele guarda a linha. Quando ele lê um `C170`, ele sabe exatamente quem é o pai (`C100`), o avô (`C010`), e toda a cadeia hierárquica até a raiz (`0000`).

3. **Injeção Dinâmica de Colunas (`service.py`)**
   - Para que as tabelas consolidadas sejam rastreáveis por período após unidas, três colunas de Metadados são injetadas nativamente em **todas as abas**:
     - `ID_DT_INI` (Extraída do bloco 0000, campo 6)
     - `ID_DT_FIN` (Extraída do bloco 0000, campo 7)
     - `ID_CNPJ` (Extraída do bloco 0000, campo 9)
   - Isso garante que a auditoria consiga filtrar na planilha consolidada qual a origem de uma determinada linha sem ambiguidade.

4. **Achatamento de Registros (Flattening)**
   - Registros `C100`, `D100` e `A100` atuam como "Pais" (Mestres de Notas/Serviços).
   - A especificação exige que, se um registro pai possuir filhos analíticos (como `C170` - Itens, `D101`/`D105` - Detalhes, `A170` - Itens de Serviço), o pai original seja suprimido (Achatado) e não seja exportado no resultado final, evitando dupla contagem de notas na validação.
   - Apenas registros pais órfãos (sem filhos exportados) são impressos na aba correspondente.
   - Esse controle é feito via a flag `has_exported_children` do `SpedRecord`, marcada automaticamente durante o processamento.

5. **Registry de Abas e Layout (`config.py`)**
   - Usamos o **Registry Pattern** (`SheetRegistry`) para eliminar lógicas encadeadas de `if/else`.
   - Todas as **38 abas** mapeadas estão registradas no `REGISTRY` global, divididas em funções por bloco:
     - **Bloco 0** (10 abas): `0000`, `0100`, `0111`, `0150`, `0190`, `0200`, `0400`, `0450`, `0500`, `0900`
     - **Bloco A** (2 abas): `A100`, `A170`
     - **Bloco C** (6 abas): `C100`, `C110`, `C170`, `C175`, `C501`, `C505`
     - **Bloco D** (3 abas): `D100`, `D101`, `D105`
     - **Bloco F** (2 abas): `F100`, `F600`
     - **Blocos I/M/P/1** (15 abas): `I001`, `M105`, `M205`, `M210`, `M410`, `M505`, `M605`, `M610`, `M810`, `P001`, `1001`, `1100`, `1500`, `1300`, `1700`
   - Cada `SheetConfig` possui um `main_reg` (registro gatilho) e uma lista de `FieldMapping` (tuplas de `source_reg`, `field_index`, `column_name`).
   - O método `add_seq()` permite registrar colunas sequenciais de forma compacta.
   - O `SheetRegistry` indexa os layouts por `main_reg`, garantindo busca de regras em $O(1)$ via `get_by_reg()`.
   - **Extensibilidade:** para adicionar uma nova aba que a Receita Federal criar, basta ir no `config.py` e plugar uma nova `SheetConfig()`. Nenhuma lógica central precisa ser reescrita.

6. **Tipagem e Conversão de Valores (`utils.py`)**
   - O módulo `parse_sped_value()` em `src/shared/utils.py` implementa uma engine de type-casting com regras ordenadas por prioridade:
     1. **Alíquotas** (`ALIQ*`): mantidas como string original com vírgula.
     2. **Campos forçados como string** (`_FORCED_STRING_FIELDS`): CNPJs, CPFs, IEs, Códigos, Chaves de NFe, etc. — nunca convertidos.
     3. **Valores decimais** (padrão `\d+,\d+`): convertidos para `float` apenas se o prefixo da coluna é semântico (`VL_*`, `REC_*`, `SLD_*`, `QTD*`, `SD_*`).
     4. **Datas** (8 dígitos em colunas `DT_*`): convertidas para `datetime.date` via `strptime('%d%m%Y')`.
     5. **Inteiros** (apenas dígitos em campos de valor): convertidos para `int`.
     6. **Default**: mantido como string (safe default).

7. **Exportação com Formatação Rich (`exporter.py`)**
   - O `ExcelExporter` gera o `.xlsx` diretamente via **XlsxWriter** (escrita de baixo nível, célula a célula), usando Pandas apenas para construção intermediária dos DataFrames.
   - **Formatação aplicada:**
     - Fonte: Calibri 10pt, alinhamento centralizado em todas as células.
     - Headers em **bold** com formato específico por tipo (texto, data, monetário).
     - Colunas de data (`DT_*`, `ID_DT_*`): formato `mm-dd-yy`.
     - Colunas de valor (`VL_*`): formato `#,##0.00`.
     - Demais colunas: formato texto `@`.
     - Largura automática: colunas compactas (8.4) para datas, valores, alíquotas e ID_CNPJ; padrão (12.25) para as demais.
     - **AutoFilter** habilitado no header de todas as abas.
   - Tratamento especial para tipos: `None`, `NaN`, `datetime`, `date`, `bool`, `Number` e fallback para string.

---

## 3. Estrutura de Diretórios (Package By Feature)

```text
conversorEFD/
├── pyproject.toml            # Configuração do projeto (deps, entry point, build)
├── files/                    # Inputs e Artefatos (Não versionado via GIT)
│   ├── consolidado/          # Pasta com N arquivos .txt para modo Batch
│   └── *.txt                 # Arquivos SPED individuais
├── src/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── models.py         # Entidade de Domínio (SpedRecord - dataclass)
│   │   ├── parser.py         # Leitor e Fragmentador dos blocos SPED (Yield Generator)
│   │   └── context.py        # SpedHierarchyTracker (Gerenciador da Árvore Genealógica)
│   ├── features/
│   │   └── converter/
│   │       ├── __init__.py
│   │       ├── main.py       # Entrypoint CLI (Argparse, Batch Router, Logging)
│   │       ├── config.py     # SheetRegistry + 38 SheetConfigs (Layouts e Dicionário)
│   │       ├── service.py    # Regras de Negócio (Mapeamento, Achatamento, Injeção)
│   │       └── exporter.py   # Output XLSX via XlsxWriter com formatação rich
│   └── shared/
│       ├── __init__.py
│       └── utils.py          # Type-casting contábil (parse_sped_value)
├── tests/
│   ├── test_consolidation_parity.py  # Suite de paridade célula a célula (Pytest)
│   └── test_exporter_formatting.py   # Validação de formatação do Excel (Pytest)
├── validate_engine.py        # Suite completa de validação do motor (7 testes)
├── run_deep_analysis.py      # Diagnóstico profundo de divergências entre Excel ref e gerado
├── ARCHITECTURE.md           # Documento de arquitetura técnica (EN)
└── DOC_ARQUITETURA_CONVERSOR.md  # Este documento (PT-BR)
```

---

## 4. Padrões e Decisões Técnicas

| Padrão / Tecnologia | Decisão | Racional |
| :--- | :--- | :--- |
| **Generators (`yield`)** | `SpedParser` | Impede alocação massiva de RAM na fase de leitura. |
| **Registry Pattern** | `SheetRegistry` com `get_by_reg()` | Busca $O(1)$ de layouts por tipo de registro, sem cascata de `if/else`. |
| **Strategy & Routing** | Processamento Batch vs Único | Reaproveita o mesmo fluxo (`ConverterService`) para ambos os cenários. |
| **State Pattern** | `SpedHierarchyTracker` | Mantém "memória" do último registro de cada tipo, permitindo lookups ancestrais. |
| **Dataclass** | `SpedRecord` | Representação leve e tipada de cada linha SPED com referência ao pai. |
| **Python Dicts vs `pd.concat`** | Acumulação via `list.append()` | $O(1)$ amortizado vs $O(N^2)$ do `pd.concat()` em loop. DataFrame criado apenas na exportação. |
| **XlsxWriter (escrita direta)** | `ExcelExporter` | Permite controle granular de formato por célula, header bold, autofilter e tipagem nativa (`write_number`, `write_datetime`, `write_string`). |
| **Flag Hierárquica** | `has_exported_children` | Evita duplicidade em abas pai (`C100`, `D100`, `A100`) quando a aba filho já foi gerada. |
| **Forced-String Fields** | `_FORCED_STRING_FIELDS` em `utils.py` | Garante que CNPJs, CPFs, códigos e chaves NF-e nunca percam zeros à esquerda por conversão numérica acidental. |

---

## 5. Estabilidade e Suíte de Validação

### 5.1 Teste de Paridade Celular (Pytest)

**`tests/test_consolidation_parity.py`**
* Abre a "Cópia Ouro" (o Excel montado manualmente que está 100% certo) e o "Arquivo Gerado" pelo motor Python.
* **Validação Estrutural:** Valida os nomes das 38 abas e se todas possuem exatamente as mesmas colunas.
* **Validação de Volume:** Conta as linhas para ter certeza que nenhum arquivo do Batch foi ignorado.
* **Validação de Paridade Celular (A Prova de Balas):** Normaliza tipagens (vírgulas → pontos, remoção de `.0` em inteiros), ordena as linhas por todas as colunas, e compara linha por linha, coluna por coluna, disparando alarme se até R$ 0,01 vier diferente.
* **Workaround documentado:** A aba `1001` na referência manual possui apenas 1 linha (esqueceram de copiar dos meses 2 a 6), o motor corretamente gera 6.

### 5.2 Teste de Formatação do Exporter (Pytest)

**`tests/test_exporter_formatting.py`**
* Gera um Excel com dados sintéticos via `ExcelExporter` e valida:
  - AutoFilter aplicado no header.
  - Fonte Calibri 10pt, Header bold, corpo sem bold.
  - Alinhamento centralizado em todas as células.
  - Formatos numéricos corretos: `mm-dd-yy` para datas, `#,##0.00` para valores, `@` para texto.
  - Largura de colunas compactas vs padrão.

### 5.3 Suite de Validação do Motor (`validate_engine.py`)

Script standalone com **7 testes** que validam cada camada do pipeline isoladamente:
1. **Registry Initialization**: Verifica que todas as configs foram registradas.
2. **Parser Standalone**: Lê arquivo avulso e conta registros.
3. **Parser Consolidated**: Lê todos os TXTs do diretório batch.
4. **Hierarchy Tracker**: Valida atribuição de pais e estado do tracker.
5. **Full Conversion Standalone**: Pipeline completo para 1 arquivo.
6. **Full Conversion Consolidated**: Pipeline completo em modo batch.
7. **Data Integrity Spot Check**: Verifica colunas ID, CNPJ, e presença das abas M210/M610 de apuração.

### 5.4 Diagnóstico Profundo (`run_deep_analysis.py`)

Script de análise offline que compara o Excel de referência com o gerado:
- Diff de abas (faltantes / extras).
- Diff de colunas por aba.
- Diff de tipagem de dados por coluna.
- Comparação célula a célula com exemplos das 3 primeiras divergências.

---

## 6. Dependências e Configuração

### `pyproject.toml`
| Dependência | Versão Mínima | Uso |
| :--- | :--- | :--- |
| `pandas` | ≥ 2.2.0 | Construção intermediária de DataFrames |
| `openpyxl` | ≥ 3.1.0 | Leitura de Excel nas validações |
| `XlsxWriter` | ≥ 3.2.0 | Escrita do Excel de saída (engine principal) |
| `pytest` | ≥ 8.0.0 (dev) | Framework de testes |
| `pytest-cov` | ≥ 5.0.0 (dev) | Cobertura de testes |

**Python:** ≥ 3.10  
**Entry Point CLI:** `conversor-efd` → `src.features.converter.main:main`

---

## 7. Como Executar

**1. Gerar arquivo consolidado (Batch):**
```bash
# Aponta para uma pasta inteira e consolida os N txts
python -m src.features.converter.main files/consolidado -o resultado_consolidado.xlsx

# Aponta para um único txt
python -m src.features.converter.main files/meu_arquivo.txt

# Com logs detalhados
python -m src.features.converter.main files/consolidado -v
```

**2. Via entry point instalado:**
```bash
conversor-efd files/consolidado -o resultado.xlsx
```

**3. Rodar Testes de Paridade e Formatação:**
```bash
python -m pytest tests/ -v
```

**4. Rodar Validação Completa do Motor:**
```bash
python validate_engine.py
```

**5. Rodar Diagnóstico Profundo:**
```bash
python run_deep_analysis.py
```
