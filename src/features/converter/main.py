import os
import sys

# Adiciona o diretório raiz ao path para permitir imports absolutos
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.core.parser import SpedParser
from src.features.converter.service import ConverterService
from src.features.converter.exporter import ExcelExporter

def main():
    txt_file = r'files\PISCOFINS_20250101_20250131_08792763000124_Retificadora_20250407173410_089AA93C7558B35149489ED7A27FB1B84B7491C8.txt'
    output_xlsx = 'resultado_conversao.xlsx'
    
    if not os.path.exists(txt_file):
        print(f"Erro: Arquivo {txt_file} não encontrado.")
        return

    parser = SpedParser(txt_file)
    exporter = ExcelExporter(output_xlsx)
    service = ConverterService(parser, exporter)
    
    service.process()
    print(f"\nProcesso finalizado. Arquivo salvo em: {output_xlsx}")

if __name__ == "__main__":
    main()
