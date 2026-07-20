"""Remove packages com backup automático e estratégia uninstall→disable."""

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from src.device import DeviceInfo
from src.scanner import Package


BACKUP_DIR = Path(__file__).parent.parent / "backups"


@dataclass
class RemovalResult:
    """Resultado de uma operação de remoção."""
    removed: List[Package] = field(default_factory=list)      # desinstalados com sucesso
    disabled: List[Package] = field(default_factory=list)     # desativados (não pôde desinstalar)
    failed: List[Package] = field(default_factory=list)       # falhas
    total: int = 0
    backup_file: str = ""
    started_at: str = ""
    finished_at: str = ""

    def success_count(self) -> int:
        return len(self.removed) + len(self.disabled)


class PackageRemover:
    """Remove packages com estratégia inteligente: uninstall com fallback para disable."""

    def __init__(self, adb, ui=None, logger=None):
        self.adb = adb
        self.ui = ui
        self.logger = logger

    def _log(self, msg: str, level: str = "info"):
        if self.logger:
            getattr(self.logger, level)(msg)

    def remove_packages(
        self, packages: List[Package], device_info: DeviceInfo = None
    ) -> RemovalResult:
        """Remove uma lista de packages, criando backup antes."""
        result = RemovalResult(total=len(packages))
        result.started_at = datetime.now().isoformat()

        # Criar backup ANTES de qualquer alteração
        backup_file = self._create_backup(packages, device_info)
        result.backup_file = backup_file
        self._log(f"Backup criado: {backup_file}")

        # Aplicar configurações anti-anúncios (independente dos packages)
        self._apply_ad_settings()

        # Processar cada package
        if self.ui:
            self.ui.start_removal_progress(len(packages))

        for i, package in enumerate(packages, 1):
            if self.ui:
                self.ui.update_progress(i, package.package_id)

            status = self._remove_single(package)

            if status == "removed":
                result.removed.append(package)
            elif status == "disabled":
                result.disabled.append(package)
            else:
                result.failed.append(package)

        if self.ui:
            self.ui.finish_progress()

        result.finished_at = datetime.now().isoformat()
        return result

    def _remove_single(self, package: Package) -> str:
        """
        Remove um único package.

        Estratégia:
        1. Tenta desinstalar (--user 0)
        2. Se falhar, tenta desativar
        3. Se falhar, marca como failed

        Returns:
            "removed", "disabled", ou "failed"
        """
        # 1. Tentar desinstalar
        if self.adb.uninstall_package(package.package_id):
            self._log(f"✓ Removido: {package.package_id}")
            return "removed"

        # 2. Fallback: desativar
        if self.adb.disable_package(package.package_id):
            self._log(f"⊘ Desativado: {package.package_id}")
            return "disabled"

        # 3. Falhou
        self._log(f"✗ Falhou: {package.package_id}", "warning")
        return "failed"

    def _apply_ad_settings(self):
        """Aplica configurações do sistema para reduzir anúncios."""
        settings = [
            ("global", "personalized_ad_enabled", "0"),
            ("secure", "user_experience_program", "0"),
            ("global", "upload_debug_log_pref", "0"),
        ]
        for namespace, key, value in settings:
            try:
                self.adb.set_setting(namespace, key, value)
            except Exception as e:
                self._log(f"Erro definindo {key}: {e}", "debug")

    def _create_backup(self, packages: List[Package], device_info: DeviceInfo) -> str:
        """Cria arquivo de backup com informações necessárias para restaurar."""
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        device_id = device_info.device_id if device_info else "unknown"
        filename = BACKUP_DIR / f"backup_{device_id}_{timestamp}.json"

        backup_data = {
            "timestamp": datetime.now().isoformat(),
            "device": device_info.to_dict() if device_info else {},
            "packages": [
                {
                    "id": p.package_id,
                    "name": p.name,
                    "category": p.category,
                    "description": p.description,
                }
                for p in packages
            ],
        }

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(backup_data, f, indent=2, ensure_ascii=False)

        return str(filename)

    def save_report(self, result: RemovalResult, filepath: str):
        """Salva relatório do processo de remoção em JSON."""
        report = {
            "started_at": result.started_at,
            "finished_at": result.finished_at,
            "backup_file": result.backup_file,
            "total": result.total,
            "success_count": result.success_count(),
            "removed": [{"id": p.package_id, "name": p.name} for p in result.removed],
            "disabled": [{"id": p.package_id, "name": p.name} for p in result.disabled],
            "failed": [{"id": p.package_id, "name": p.name} for p in result.failed],
        }
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
