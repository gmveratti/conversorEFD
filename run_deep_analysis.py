import pandas as pd
import numpy as np

def run_deep_analysis(orig_path, gen_path):
    print("Iniciando Diagnóstico Profundo...")
    try:
        xls_orig = pd.ExcelFile(orig_path)
        xls_gen = pd.ExcelFile(gen_path)
    except Exception as e:
        print(f"Erro ao abrir os arquivos: {e}")
        return

    sheets_orig = set(xls_orig.sheet_names)
    sheets_gen = set(xls_gen.sheet_names)

    print(f"\n--- Análise de Abas (Sheets) ---")
    print(f"Abas no Original: {len(sheets_orig)}")
    print(f"Abas no Gerado: {len(sheets_gen)}")
    
    missing_in_gen = sheets_orig - sheets_gen
    extra_in_gen = sheets_gen - sheets_orig
    
    if missing_in_gen:
        print(f"Faltando no Gerado: {missing_in_gen}")
    if extra_in_gen:
        print(f"Extra no Gerado (não tem na referência): {extra_in_gen}")

    common_sheets = sorted(list(sheets_orig.intersection(sheets_gen)))
    print(f"\nAbas em comum ({len(common_sheets)}): {common_sheets}")

    for sheet in common_sheets:
        print(f"\n======================================")
        print(f"Analisando Aba: {sheet}")
        print(f"======================================")
        try:
            df_orig = pd.read_excel(orig_path, sheet_name=sheet)
            df_gen = pd.read_excel(gen_path, sheet_name=sheet)
            
            # Comparação de Linhas
            print(f"- Volume de Dados:")
            print(f"  Linhas Original: {len(df_orig)}")
            print(f"  Linhas Gerado: {len(df_gen)}")
            if len(df_orig) != len(df_gen):
                print(f"  [!] DIVERGÊNCIA: Diferença de {len(df_gen) - len(df_orig)} linhas.")
            
            # Comparação de Colunas
            cols_orig = list(df_orig.columns)
            cols_gen = list(df_gen.columns)
            print(f"- Estrutura de Colunas:")
            print(f"  Colunas Original: {len(cols_orig)}")
            print(f"  Colunas Gerado: {len(cols_gen)}")
            
            if cols_orig != cols_gen:
                missing_cols = [c for c in cols_orig if c not in cols_gen]
                extra_cols = [c for c in cols_gen if c not in cols_orig]
                print("  [!] DIVERGÊNCIA NAS COLUNAS:")
                if missing_cols:
                    print(f"    Faltando no Gerado: {missing_cols}")
                if extra_cols:
                    print(f"    Extra no Gerado: {extra_cols}")
                
                # Para continuar a comparação de dados, focamos nas comuns
                common_cols = [c for c in cols_orig if c in cols_gen]
            else:
                print("  [OK] Colunas idênticas.")
                common_cols = cols_orig
            
            # Comparação de Tipos de Dados
            print(f"- Tipagem de Dados (Primeiras 5 divergências listadas):")
            type_diff_count = 0
            for col in common_cols:
                type_orig = df_orig[col].dtype
                type_gen = df_gen[col].dtype
                if type_orig != type_gen:
                    if type_diff_count < 5:
                        print(f"  [!] Coluna '{col}': Original ({type_orig}) != Gerado ({type_gen})")
                    type_diff_count += 1
            if type_diff_count > 5:
                print(f"  ... e mais {type_diff_count - 5} colunas com tipos diferentes.")
            elif type_diff_count == 0:
                print("  [OK] Todos os tipos de dados básicos coincidem.")

            # Comparação de Dados
            print(f"- Paridade de Dados (célula a célula):")
            # Alinha tamanhos para evitar erro de índice
            min_rows = min(len(df_orig), len(df_gen))
            if min_rows == 0:
                print("  Aba vazia em um dos arquivos ou ambos.")
                continue
                
            # Preenche NAs para poder comparar
            df_orig_comp = df_orig[common_cols].head(min_rows).fillna('__NA__')
            df_gen_comp = df_gen[common_cols].head(min_rows).fillna('__NA__')
            
            # Força o mesmo tipo (string) para evitar falso negativo de float vs string na matriz de igualdade inicial
            df_orig_str = df_orig_comp.astype(str)
            df_gen_str = df_gen_comp.astype(str)
            
            matches = (df_orig_str == df_gen_str)
            mismatch_mask = ~matches
            
            total_cells = matches.size
            total_mismatches = mismatch_mask.sum().sum()
            
            if total_mismatches == 0:
                print("  [OK] 100% de paridade nos dados (entre as colunas comuns e linhas correspondentes)!")
            else:
                print(f"  [!] DIVERGÊNCIA NOS DADOS: {total_mismatches} células com valores diferentes ({(total_mismatches/total_cells)*100:.2f}% de erro).")
                
                # Mostra alguns exemplos de erros
                print("  Exemplos de diferenças (primeiras 3):")
                err_count = 0
                for col in common_cols:
                    if mismatch_mask[col].any():
                        bad_rows = mismatch_mask[mismatch_mask[col]].index
                        for r in bad_rows:
                            val_orig = df_orig_comp.loc[r, col]
                            val_gen = df_gen_comp.loc[r, col]
                            print(f"    Linha {r+2} (Excel), Coluna '{col}': Original='{val_orig}' | Gerado='{val_gen}'")
                            err_count += 1
                            if err_count >= 3:
                                break
                    if err_count >= 3:
                        break

        except Exception as e:
            print(f"  Erro ao analisar a aba {sheet}: {e}")

if __name__ == "__main__":
    orig = r'files\Cópia de 01.2025 EFD_CONTRIB18022026162144.xlsx'
    gen = 'resultado_conversao.xlsx'
    run_deep_analysis(orig, gen)
