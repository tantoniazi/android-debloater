"""Restaura packages removidos usando arquivos de backup."""

import json
from pathlib import Path
from typing import List, Optional


BACKUP_DIR = Path(__file__).parent.parent / "backups"


class PackageRestorer:
    """Restaura packages usando backups criados pelo Remover."""

    def __init__(self, adb, ui=None, logger=None):
        self.adb = adb
        self.ui = ui
        self.logger = logger

    def _log(self, msg: str, level: str = "info"):
        if self.logger:
            getattr(self.logger, level)(msg)

    def find_latest_backup(self) -> Optional[str]:
        """Encontra o backup mais recente."""
        if not BACKUP_DIR.exists():
            return None

        backups = sorted(
            BACKUP_DIR.glob("backup_*.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        return str(backups[0]) if backups else None

    def list_backups(self) -> List[dict]:
        """Lista todos os backups disponíveis."""
        if not BACKUP_DIR.exists():
            return []

        backups = []
        for backup_file in sorted(BACKUP_DIR.glob("backup_*.json"), reverse=True):
            try:
                with open(backup_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    backups.append({
                        "file": str(backup_file),
                        "timestamp": data.get("timestamp"),
                        "device": data.get("device", {}).get("model", "unknown"),
                        "packages_count": len(data.get("packages", [])),
                    })
            except Exception as e:
                self._log(f"Erro lendo {backup_file}: {e}", "warning")

        return backups

    def restore(self, backup_file: str) -> dict:
        """
        Restaura packages de um arquivo de backup.

        Returns:
            dict com {"restored": [], "failed": []}
        """
        try:
            with open(backup_file, "r", encoding="utf-8") as f:
                backup_data = json.load(f)
        except Exception as e:
            self._log(f"Erro carregando backup: {e}", "error")
            if self.ui:
                self.ui.error(f"Erro carregando backup: {e}")
            return {"restored": [], "failed": []}

        packages = backup_data.get("packages", [])

        if self.ui:
            self.ui.info(f"Restaurando {len(packages)} packages do backup...")
            self.ui.start_removal_progress(len(packages))

        restored = []
        failed = []

        for i, pkg in enumerate(packages, 1):
            pkg_id = pkg["id"]

            if self.ui:
                self.ui.update_progress(i, pkg_id)

            # Tentar reinstalar primeiro (se foi desinstalado)
            if self.adb.install_existing(pkg_id):
                restored.append(pkg_id)
                self._log(f"✓ Restaurado: {pkg_id}")
                continue

            # Tentar reativar (se foi desativado)
            if self.adb.enable_package(pkg_id):
                restored.append(pkg_id)
                self._log(f"✓ Reativado: {pkg_id}")
                continue

            failed.append(pkg_id)
            self._log(f"✗ Falha ao restaurar: {pkg_id}", "warning")

        if self.ui:
            self.ui.finish_progress()
            self.ui.success(f"Restaurados: {len(restored)}")
            if failed:
                self.ui.warning(f"Falhas: {len(failed)}")

        return {"restored": restored, "failed": failed}
