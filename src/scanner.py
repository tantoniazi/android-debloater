"""Scanner de packages - detecta bloatware baseado na marca do dispositivo."""

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Set

from src.device import DeviceInfo


DATA_DIR = Path(__file__).parent.parent / "data"


@dataclass
class Package:
    """Representa um package detectado."""
    package_id: str
    name: str = ""
    description: str = ""
    category: str = ""      # ads, tracking, bloatware, google, thirdparty
    severity: str = "safe"  # safe, moderate, risky
    source: str = ""        # xiaomi, common, etc.


@dataclass
class ScanResult:
    """Resultado de um scan completo."""
    device: DeviceInfo = None
    installed_count: int = 0
    detected: Dict[str, List[Package]] = field(default_factory=dict)  # category -> [Package]
    protected: List[str] = field(default_factory=list)                 # packages críticos encontrados

    def total_detected(self) -> int:
        return sum(len(pkgs) for pkgs in self.detected.values())

    def get_all_packages(self) -> List[Package]:
        result = []
        for pkgs in self.detected.values():
            result.extend(pkgs)
        return result


class PackageScanner:
    """Escaneia o dispositivo e identifica bloatware baseado em bases de dados JSON."""

    CATEGORIES = ["ads", "tracking", "bloatware", "google", "thirdparty"]

    def __init__(self, adb, device_info: DeviceInfo, logger=None):
        self.adb = adb
        self.device_info = device_info
        self.logger = logger
        self.brand_data = self._load_brand_data(device_info.brand)
        self.common_data = self._load_brand_data("common")
        self.critical_packages = self._load_critical()

    def _log(self, msg: str, level: str = "debug"):
        if self.logger:
            getattr(self.logger, level)(msg)

    def _load_brand_data(self, brand: str) -> Dict:
        """Carrega dados de bloatware de uma marca do arquivo JSON."""
        brand_file = DATA_DIR / "brands" / f"{brand}.json"
        if not brand_file.exists():
            self._log(f"Base de dados não encontrada para: {brand}", "warning")
            return {"packages": []}
        try:
            with open(brand_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            self._log(f"Erro carregando {brand_file}: {e}", "error")
            return {"packages": []}

    def _load_critical(self) -> Set[str]:
        """Carrega lista de packages que JAMAIS devem ser removidos."""
        critical_file = DATA_DIR / "critical.json"
        if not critical_file.exists():
            return set()
        try:
            with open(critical_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return set(data.get("packages", []))
        except Exception as e:
            self._log(f"Erro carregando critical.json: {e}", "error")
            return set()

    def scan(self) -> ScanResult:
        """Executa um scan completo do dispositivo."""
        result = ScanResult(device=self.device_info)

        # Obter lista de packages instalados
        installed = set(self.adb.list_packages())
        result.installed_count = len(installed)
        self._log(f"Total de packages instalados: {result.installed_count}", "info")

        # Inicializar categorias
        for cat in self.CATEGORIES:
            result.detected[cat] = []

        # Coletar todas as definições (brand + common)
        all_definitions = []
        for pkg in self.brand_data.get("packages", []):
            pkg["_source"] = self.device_info.brand
            all_definitions.append(pkg)
        for pkg in self.common_data.get("packages", []):
            pkg["_source"] = "common"
            all_definitions.append(pkg)

        # Detectar packages
        seen = set()
        for pkg_def in all_definitions:
            pkg_id = pkg_def.get("id")
            if not pkg_id or pkg_id in seen:
                continue
            seen.add(pkg_id)

            # Package está instalado?
            if pkg_id not in installed:
                continue

            # É crítico? Ignorar.
            if pkg_id in self.critical_packages:
                result.protected.append(pkg_id)
                self._log(f"Package crítico protegido: {pkg_id}", "warning")
                continue

            # Adicionar à categoria
            category = pkg_def.get("category", "bloatware")
            if category not in self.CATEGORIES:
                category = "bloatware"

            pkg = Package(
                package_id=pkg_id,
                name=pkg_def.get("name", pkg_id),
                description=pkg_def.get("description", ""),
                category=category,
                severity=pkg_def.get("severity", "safe"),
                source=pkg_def["_source"],
            )
            result.detected[category].append(pkg)

        return result

    def get_by_categories(
        self, scan_result: ScanResult, categories: List[str]
    ) -> List[Package]:
        """Retorna packages de categorias específicas."""
        result = []
        for cat in categories:
            if cat in scan_result.detected:
                result.extend(scan_result.detected[cat])
        return result

    def save_report(self, scan_result: ScanResult, filepath: str):
        """Salva relatório do scan em JSON."""
        report = {
            "device": scan_result.device.to_dict() if scan_result.device else {},
            "installed_count": scan_result.installed_count,
            "total_detected": scan_result.total_detected(),
            "protected": scan_result.protected,
            "detected": {
                cat: [
                    {
                        "id": p.package_id,
                        "name": p.name,
                        "description": p.description,
                        "severity": p.severity,
                        "source": p.source,
                    }
                    for p in pkgs
                ]
                for cat, pkgs in scan_result.detected.items()
            },
        }
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
