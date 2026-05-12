# EFD PIS/COFINS to Excel Converter - Technical Architecture

## 1. Resumo Executivo (Executive Summary)
Este documento descreve a arquitetura do motor de conversão de SPED EFD PIS/COFINS para Microsoft Excel. O sistema foi desenhado para processar desde arquivos individuais até lotes de arquivos (meses sucessivos) de forma consolidada, entregando uma paridade analítica rigorosa com ferramentas de mercado padrão. O projeto adere aos princípios de **Package by Feature**, alta coesão e baixo acoplamento.

## 2. Contexto e Restrições (Context & Constraints)
* **Estrutura do SPED:** Os arquivos TXT do SPED são relacionais através de hierarquia sequencial (ex: um registro `C100` é "pai" dos registros `C170` que vêm nas linhas subsequentes).
* **Paridade Estrita:** O sistema foi parametrizado para não perder espaços em branco (`strip`) nem "forçar" inferência de tipos onde a ferramenta de referência mantém os dados originais.
* **Volume de Dados:** Um único arquivo SPED pode ter centenas de milhares de linhas. A consolidação em lote (Batch) de 6 a 12 meses requer acúmulo eficiente em memória para evitar *Out of Memory (OOM)*.

## 3. Arquitetura do Sistema (Proposed Architecture)

A solução está estruturada num modelo de **Pipeline de Conversão Batch-capable**, com os seguintes componentes-chave:

```mermaid
graph TD
    A[CLI / main.py] --> B{Input Router}
    B -->|File| C[Single File Loop]
    B -->|Directory| D[Sorted Files Loop]
    
    C --> E[ConverterService]
    D --> E
    
    subgraph Engine
        E -->|Lê linha a linha| F[SpedParser]
        F -->|Identifica Contexto| G[SpedHierarchyTracker]
        F -->|Mapeia Layout| H[SheetRegistry]
        G -->|Associa| H
    end
    
    H -->|Acumula O_1| I[Data Accumulator]
    I -->|Filtra Pais Órfãos| J[ExcelExporter]
    J --> K[(resultado.xlsx)]
```

### Componentes Principais:
1. **`main.py` (Input Router):** Lida com o roteamento da entrada. Identifica se o alvo é um único `.txt` ou uma pasta. Em caso de pasta, ordena os arquivos alfabeticamente/cronologicamente.
2. **`SpedParser`:** Emprega o padrão *Generator* (utilizando `yield`). Lê o SPED linha a linha, evitando carregar o TXT completo na RAM, e divide os blocos.
3. **`SpedHierarchyTracker`:** Componente de estado (`State Pattern`). Lembra o último registro "pai" processado na hierarquia (ex: "Qual foi o último C100 que passou?") para poder popular os dados de pais nas abas dos filhos.
4. **`SheetRegistry` e `SheetConfig`:** Padrão *Registry*. Em vez de iterar sobre 30 layouts possíveis a cada linha lida, o Registry indexa os layouts por gatilho (`main_reg`), garantindo busca de regras em $O(1)$.
5. **`ConverterService`:** A central de orquestração de negócios. Mapeia as linhas usando a configuração. Ela implementa a regra do "Achatamento de Registros Pai": registros como `C100` e `D100` são removidos da planilha pai se possuírem linhas filhas correspondentes (como `C170`).
6. **`ExcelExporter`:** Abstração de I/O que transforma os dicionários acumulados em um arquivo Excel via Pandas e OpenPyXL.

## 4. Padrões e Decisões Técnicas (Pattern & Technology Decisions)

| Padrão / Tecnologia | Decisão | Racional |
| :--- | :--- | :--- |
| **Iterators / Generators** | *SpedParser* | Impede alocação massiva de RAM na fase de leitura. |
| **Strategy & Routing** | Processamento Batch vs Único | Permite reaproveitar o mesmo fluxo (Service) para consolidação em lote iterando sequencialmente os *parsers*. |
| **Python Dicts vs Pandas Concat** | Acumulação na Memória | O uso de `pd.concat()` dentro de um loop tem complexidade $O(N^2)$. Acumular usando `list.append()` puro em Python é $O(1)$ e posterga o carregamento para o Dataframe apenas para a etapa final do *Export*. |
| **Flag Hierárquica (`has_exported_children`)** | Regra de Negócio EFD | Evita duplicidade de dados em planilhas mãe (`C100`) onde a especificação contábil de referência exige que o pai seja suprimido caso a aba filho (`C170`) seja gerada. |

## 5. Recomendações de Estrutura de Diretórios (Directory Structure)

Seguindo **Package by Feature**, o projeto encontra-se atualmente encapsulado:

```
conversorEFD/
├── files/                   # Inputs e Artefatos (Não versionado via GIT)
├── src/
│   ├── core/
│   │   ├── models.py        # Entidade de Domínio (SpedRecord)
│   │   ├── parser.py        # Leitor I/O nativo
│   │   └── context.py       # Engine de Estado/Hierarquia
│   ├── features/
│   │   └── converter/
│   │       ├── main.py      # Entrypoint e Batch Router
│   │       ├── config.py    # SheetConfigs (Layouts e Dicionário de Dados)
│   │       ├── service.py   # Regras de transformação e consolidação
│   │       └── exporter.py  # Geração do arquivo físico
│   └── shared/
│       └── utils.py         # Type casting específico para o ecossistema contábil
└── ARCHITECTURE.md          # Este documento
```

## 6. Trade-offs e Riscos (Trade-offs & Risks)

- **Consumo de Memória na Consolidação (In-Memory Accumulation):**
  - *Decisão:* Os dados são mantidos na RAM via listas e convertidos em DataFrames ao final.
  - *Risco:* Ao processar múltiplos anos simultaneamente, o Python pode bater no limite de RAM do servidor/máquina local.
  - *Mitigação:* Se o tráfego se tornar proibitivo no futuro, o `ExcelExporter` deverá ser reescrito para utilizar *openpyxl.write_only* com *flush* para o disco a cada N linhas, eliminando o acúmulo na RAM.
- **Limpeza do Tracker no Batch:** 
  - *Decisão:* O `SpedHierarchyTracker` é re-instanciado a cada arquivo na fila. 
  - *Consequência Positiva:* Garante que registros não sejam misturados entre diferentes períodos fiscais.

## 7. Abordagem de Validação (Validation Approach)

O sistema possui uma camada acoplada de testes empíricos (`run_deep_analysis.py`). Para validar que modificações no `ConverterService` não causam regressões:
1. Gera-se o arquivo alvo (Single ou Consolidated).
2. O script iterará sobre todas as abas, confirmando contagem de linhas, colunas, metadados (tipos flutuantes/strings) e fará um diff matriz 1:1 nas células em $O(N)$ usando validação booleana via NumPy.
