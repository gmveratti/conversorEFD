import argparse
import logging
import os
import sys

from src.core.parser import SpedParser
from src.features.converter.service import ConverterService
from src.features.converter.exporter import ExcelExporter


def setup_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        datefmt="%H:%M:%S",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Conversor de EFD PIS/COFINS para Excel"
    )
    parser.add_argument(
        "input_file",
        help="Caminho do arquivo SPED EFD (.txt)",
    )
    parser.add_argument(
        "-o", "--output",
        default="resultado_conversao.xlsx",
        help="Caminho do arquivo Excel de saída (default: resultado_conversao.xlsx)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Ativa logs detalhados (DEBUG)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    setup_logging(args.verbose)

    logger = logging.getLogger(__name__)

    if not os.path.exists(args.input_file):
        logger.error("File not found: %s", args.input_file)
        sys.exit(1)

    parser = SpedParser(args.input_file)
    exporter = ExcelExporter(args.output)
    service = ConverterService(parser, exporter)

    service.process()
    logger.info("Done. Output saved to: %s", args.output)


if __name__ == "__main__":
    main()
