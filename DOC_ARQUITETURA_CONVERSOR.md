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

2. **Parsing e Tracking Hierárquico (`parser.py` e `context.py`)**
   - O SPED é um arquivo estruturado onde os registros possuem dependência de estado (Ex: o Item `C170` pertence à Nota `C100`).
   - O `SpedParser` itera pelas linhas e o `SpedHierarchyTracker` age como uma "memória viva" (`State Machine`).
   - Quando ele lê um `C100`, ele guarda a linha. Quando ele lê um `C170`, ele sabe exatamente quem é o pai (`C100`), o avô (`0140`), e até a raiz (`0000`).

3. **Injeção Dinâmica de Colunas (`service.py`)**
   - Para que as tabelas consolidadas sejam rastreáveis por período após unidas, três colunas de Metadados são injetadas nativamente em **todas as abas**:
     - `ID_DT_INI` (Extraída do bloco 0000)
     - `ID_DT_FIN` (Extraída do bloco 0000)
     - `ID_CNPJ` (Extraída do bloco 0000)
   - Isso garante que a auditoria consiga filtrar na planilha gigante qual a origem de uma determinada linha sem ambiguidade.

4. **Achatamento de Registros (Flattening)**
   - Algumas abas, como `C100` e `D100`, atuam como "Pais" (Mestres de Notas). 
   - A especificação exige que, se um `C100` possuir filhos analíticos (como `C170` - Itens), o pai original seja suprimido (Achatado) e não seja exportado no resultado final, evitando dupla contagem de notas na validação. 
   - Apenas `C100` orfãos (sem itens) são impressos.

5. **Registry de Abas e Layout (`config.py`)**
   - Usamos o **Registry Pattern** para eliminar lógicas encadeadas de `if/else`.
   - Todas as mais de 30 abas mapeadas (`0150`, `C170`, `M205`, `F600`, etc.) possuem a sua assinatura registrada. O sistema consulta um dicionário e mapeia as colunas extraindo diretamente do array do arquivo TXT.
   - Extensibilidade garantida: para adicionar uma nova aba que a Receita Federal criar, basta ir no `config.py` e plugar uma nova `SheetConfig()`. Nenhuma lógica central precisa ser reescrita.

6. **Exportação Batch (`exporter.py`)**
   - Após tabular as listas, o exportador utiliza o `pandas` com a engine `xlsxwriter`.
   - Se for passado 1 arquivo, ele gera o XLSX para 1 arquivo. Se forem 6 (semestre), ele concatena a memória (fazendo o *append* linear das listas de dados) e imprime tudo agrupado nas devidas abas do Excel.

---

## 3. Estrutura de Diretórios (Package By Feature)

```text
src/features/converter/
├── __init__.py
├── main.py          # Ponto de entrada CLI (Agrega comandos, verbosidade)
├── service.py       # Regra de Negócio (Consolidação, Deleção de Órfãos, Injeção)
├── config.py        # Mapeamento do Layout (Abas, Índices, Onde a mágica do Dicionário acontece)
├── parser.py        # Leitor e Fragmentador dos blocos SPED (Yield Generator)
└── exporter.py      # Output e Geração do XLSX via Pandas
src/core/
├── __init__.py
├── context.py       # SpedHierarchyTracker (Gerenciador da Árvore Genealógica das Linhas)
└── utils.py         # Tratamento e tipagem (Conversão de vírgula, formatação de datas)
```

---

## 4. Estabilidade e Suíte de Validação (Pytest)

Para atestar o conversor para ir para a produção, construímos uma suite rigorosa: `tests/test_consolidation_parity.py`.
* A suite abre a "Cópia Ouro" (O Excel montado manualmente que está 100% certo) e o "Arquivo Gerado" pelo motor python.
* **Validação Estrutural:** Valida os nomes das 30+ Abas e se todas possuem exatamente as mesmas colunas.
* **Validação de Volume:** Conta as linhas para ter certeza que nenhum arquivo do *Batch* foi ignorado.
* **Validação de Paridade Celular (A Prova de Balas):** Normaliza tipagens (escala de virgulas x pontos, zeros) e compara linha por linha, coluna por coluna, disparando alarme se até mesmo R$ 0,01 vier diferente da original em qualquer uma das milhares de linhas geradas.

---

## 5. Como Executar

**1. Gerar arquivo consolidado:**
\`\`\`powershell
# Aponta para uma pasta inteira e consolida os N txts
python -m src.features.converter.main files/consolidado

# Aponta para um único txt
python -m src.features.converter.main arquivos_sped/meu_arquivo.txt
\`\`\`

**2. Rodar Teste de Paridade:**
\`\`\`powershell
python -m pytest tests/test_consolidation_parity.py -v
\`\`\`
