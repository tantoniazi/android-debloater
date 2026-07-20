#!/usr/bin/env python3
"""
Android Debloater Universal
Ferramenta cross-brand para remover bloatware e desativar anúncios.

Uso:
    python debloater.py                    # Modo interativo
    python debloater.py --scan             # Apenas escanear
    python debloater.py --category ads     # Remover categoria específica
    python debloater.py --restore          # Restaurar packages
    python debloater.py --help             # Ajuda
"""

import sys
import argparse
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent))

from src.adb import ADBWrapper
from src.device import DeviceDetector
from src.scanner import PackageScanner
from src.remover import PackageRemover
from src.restorer import PackageRestorer
from src.ui import UI
from src.logger import setup_logger


def parse_args():
    parser = argparse.ArgumentParser(
        description="Android Debloater Universal - Remove bloatware e anúncios",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python debloater.py                          # Modo interativo (recomendado)
  python debloater.py --scan                   # Só escanear (não remove nada)
  python debloater.py --category ads           # Remover só anúncios
  python debloater.py --category ads,bloatware # Múltiplas categorias
  python debloater.py --restore                # Restaurar removidos
  python debloater.py --list-brands            # Listar marcas suportadas
  python debloater.py --report report.json     # Salvar relatório
        """,
    )
    parser.add_argument("--scan", action="store_true", help="Apenas escanear sem remover")
    parser.add_argument(
        "--category",
        type=str,
        help="Categorias a remover (ads,bloatware,tracking,google,thirdparty)",
    )
    parser.add_argument("--auto-confirm", action="store_true", help="Não pedir confirmações")
    parser.add_argument("--restore", action="store_true", help="Restaurar packages da última sessão")
    parser.add_argument(
        "--restore-file", type=str, help="Restaurar de arquivo backup específico"
    )
    parser.add_argument("--list-brands", action="store_true", help="Listar marcas suportadas")
    parser.add_argument("--report", type=str, help="Salvar relatório em arquivo (JSON)")
    parser.add_argument("-v", "--verbose", action="store_true", help="Modo verbose")
    parser.add_argument("--version", action="version", version="Android Debloater v1.0.0")
    return parser.parse_args()


def main():
    args = parse_args()
    logger = setup_logger(verbose=args.verbose)
    ui = UI()

    try:
        # Banner
        ui.show_banner()

        # Listar marcas
        if args.list_brands:
            ui.show_brands()
            return 0

        # Inicializar ADB
        adb = ADBWrapper(logger=logger)
        if not adb.check_installed():
            ui.error("ADB não encontrado. Instale android-tools primeiro.")
            ui.info("Linux: sudo pacman -S android-tools (Arch) / sudo apt install android-tools-adb (Debian)")
            ui.info("macOS: brew install android-platform-tools")
            ui.info("Windows: https://developer.android.com/tools/releases/platform-tools")
            return 1

        ui.success(f"ADB v{adb.get_version()} detectado")

        # Verificar conexão
        if not adb.check_device():
            ui.error("Nenhum dispositivo conectado!")
            ui.info("1. Conecte o telefone via USB")
            ui.info("2. Habilite 'Depuração USB' em Opções do Desenvolvedor")
            ui.info("3. Autorize a conexão no telefone")
            return 1

        device_id = adb.get_device_id()
        ui.success(f"Dispositivo conectado: {device_id}")

        # Detectar dispositivo
        detector = DeviceDetector(adb)
        device_info = detector.detect()
        ui.show_device_info(device_info)

        # Restaurar (se solicitado)
        if args.restore or args.restore_file:
            restorer = PackageRestorer(adb, ui=ui, logger=logger)
            backup_file = args.restore_file or restorer.find_latest_backup()
            if not backup_file:
                ui.error("Nenhum backup encontrado")
                return 1
            restorer.restore(backup_file)
            return 0

        # Scanner
        scanner = PackageScanner(adb, device_info, logger=logger)
        ui.info("🔍 Escaneando packages instalados...")
        scan_result = scanner.scan()

        ui.show_scan_summary(scan_result)

        # Só scan?
        if args.scan:
            if args.report:
                scanner.save_report(scan_result, args.report)
                ui.success(f"Relatório salvo em: {args.report}")
            ui.info("Modo scan: nenhum package foi alterado")
            return 0

        # Selecionar categorias
        if args.category:
            categories = [c.strip() for c in args.category.split(",")]
            selected = scanner.get_by_categories(scan_result, categories)
        else:
            selected = ui.select_categories(scan_result)

        if not selected:
            ui.warning("Nenhum package selecionado")
            return 0

        # Confirmar
        if not args.auto_confirm:
            if not ui.confirm_removal(selected):
                ui.info("Cancelado pelo usuário")
                return 0

        # Executar remoção
        remover = PackageRemover(adb, ui=ui, logger=logger)
        result = remover.remove_packages(selected, device_info=device_info)

        # Resumo final
        ui.show_removal_summary(result)

        # Relatório
        if args.report:
            remover.save_report(result, args.report)
            ui.success(f"Relatório salvo em: {args.report}")

        # Recomendações manuais
        ui.show_manual_recommendations(device_info)

        return 0

    except KeyboardInterrupt:
        ui.warning("\n\nInterrompido pelo usuário")
        return 130
    except Exception as e:
        logger.exception("Erro fatal")
        ui.error(f"Erro: {e}")
        if args.verbose:
            raise
        return 1


if __name__ == "__main__":
    sys.exit(main())
