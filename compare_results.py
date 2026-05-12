import pandas as pd
import numpy as np

def compare_excels(original_path, generated_path, sheet_name):
    print(f"\n--- Comparando Aba: {sheet_name} ---")
    try:
        df_orig = pd.read_excel(original_path, sheet_name=sheet_name).fillna('')
        df_gen = pd.read_excel(generated_path, sheet_name=sheet_name).fillna('')

        # Verifica se as colunas mapeadas na engine existem no original e coincidem
        common_cols = [c for c in df_gen.columns if c in df_orig.columns]
        print(f"Colunas comparadas ({len(common_cols)}): {common_cols}")

        if df_orig.empty or df_gen.empty:
            print("Uma das abas está vazia.")
            return

        # Amostra para comparação (primeiras 5 linhas)
        orig_sample = df_orig[common_cols].head(5).astype(str).values.tolist()
        gen_sample = df_gen[common_cols].head(5).astype(str).values.tolist()

        match_count = 0
        for i in range(min(len(orig_sample), len(gen_sample))):
            if orig_sample[i] == gen_sample[i]:
                match_count += 1
            else:
                print(f"Diferença encontrada na linha {i+1}:")
                for j, col in enumerate(common_cols):
                    if orig_sample[i][j] != gen_sample[i][j]:
                        print(f"  Coluna '{col}': Original='{orig_sample[i][j]}' vs Gerado='{gen_sample[i][j]}'")

        print(f"Resultado: {match_count}/{min(len(orig_sample), len(gen_sample))} linhas idênticas na amostra.")

    except Exception as e:
        print(f"Erro ao comparar aba {sheet_name}: {e}")

if __name__ == "__main__":
    orig = r'files\Cópia de 01.2025 EFD_CONTRIB18022026162144.xlsx'
    gen = 'resultado_conversao.xlsx'
    
    for sheet in ['0000', '0150', 'C170', 'M210', '1100']:
        compare_excels(orig, gen, sheet)
