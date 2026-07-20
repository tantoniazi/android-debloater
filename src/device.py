"""Detecção automática de marca e modelo do dispositivo Android."""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional


@dataclass
class DeviceInfo:
    """Informações do dispositivo detectado."""
    brand: str = ""              # Chave normalizada: xiaomi, samsung, motorola, etc.
    brand_display: str = ""      # Nome de exibição: "Xiaomi", "Samsung"
    manufacturer: str = ""       # Fabricante bruto
    model: str = ""              # Modelo (ex: "23090RA98G")
    model_name: str = ""         # Nome comercial (ex: "Poco X7 Pro")
    android_version: str = ""    # Versão do Android
    sdk: str = ""                # SDK level
    build_id: str = ""           # Build ID
    os_variant: str = ""         # MIUI, HyperOS, OneUI, ColorOS, etc.
    os_version: str = ""         # Versão do OS variant
    device_id: str = ""          # ID do dispositivo (serial ADB)
    total_packages: int = 0      # Total de packages instalados

    def to_dict(self) -> Dict:
        return asdict(self)


# Mapeamento fabricante → brand key
BRAND_MAPPING = {
    "xiaomi": "xiaomi",
    "redmi": "xiaomi",
    "poco": "xiaomi",
    "samsung": "samsung",
    "motorola": "motorola",
    "moto": "motorola",
    "lenovo": "motorola",  # Lenovo compra Motorola, mesmos bloatwares
    "realme": "realme",
    "oppo": "oppo",
    "oneplus": "oneplus",
    "vivo": "vivo",
    "iqoo": "vivo",
    "huawei": "huawei",
    "honor": "huawei",
    "google": "google",
    "asus": "asus",
    "sony": "sony",
    "nokia": "nokia",
    "lg": "lg",
    "tcl": "tcl",
}

BRAND_DISPLAY_NAMES = {
    "xiaomi": "Xiaomi / Redmi / Poco",
    "samsung": "Samsung",
    "motorola": "Motorola / Lenovo",
    "realme": "Realme",
    "oppo": "Oppo",
    "oneplus": "OnePlus",
    "vivo": "Vivo / iQOO",
    "huawei": "Huawei / Honor",
    "google": "Google Pixel",
    "asus": "ASUS",
    "sony": "Sony Xperia",
    "nokia": "Nokia",
    "lg": "LG",
    "tcl": "TCL",
    "unknown": "Desconhecido",
}


class DeviceDetector:
    """Detecta informações do dispositivo Android conectado."""

    def __init__(self, adb):
        self.adb = adb

    def detect(self) -> DeviceInfo:
        """Detecta e retorna informações completas do dispositivo."""
        info = DeviceInfo()

        # Propriedades básicas
        info.manufacturer = self.adb.get_prop("ro.product.manufacturer").lower()
        info.model = self.adb.get_prop("ro.product.model")
        info.model_name = (
            self.adb.get_prop("ro.product.marketname")
            or self.adb.get_prop("ro.product.vendor.marketname")
            or self.adb.get_prop("ro.product.odm.marketname")
            or info.model
        )
        info.android_version = self.adb.get_prop("ro.build.version.release")
        info.sdk = self.adb.get_prop("ro.build.version.sdk")
        info.build_id = self.adb.get_prop("ro.build.display.id")
        info.device_id = self.adb.get_device_id() or ""

        # Detectar marca (brand key)
        info.brand = self._detect_brand(info)
        info.brand_display = BRAND_DISPLAY_NAMES.get(info.brand, info.brand.title())

        # Detectar OS variant
        info.os_variant, info.os_version = self._detect_os_variant(info.brand)

        # Contar packages
        try:
            info.total_packages = len(self.adb.list_packages())
        except Exception:
            info.total_packages = 0

        return info

    def _detect_brand(self, info: DeviceInfo) -> str:
        """Detecta a chave da marca com base em manufacturer/model."""
        # Verificar manufacturer primeiro
        manufacturer_lower = info.manufacturer.lower()
        for key, brand in BRAND_MAPPING.items():
            if key in manufacturer_lower:
                return brand

        # Verificar model como fallback
        model_lower = info.model.lower()
        for key, brand in BRAND_MAPPING.items():
            if key in model_lower:
                return brand

        # Verificar brand property
        brand_prop = self.adb.get_prop("ro.product.brand").lower()
        for key, brand in BRAND_MAPPING.items():
            if key in brand_prop:
                return brand

        return "unknown"

    def _detect_os_variant(self, brand: str) -> tuple:
        """Detecta a variante do OS (MIUI, HyperOS, OneUI, etc.)."""
        if brand == "xiaomi":
            hyperos = self.adb.get_prop("ro.mi.os.version.name")
            if hyperos:
                return "HyperOS", hyperos
            miui = self.adb.get_prop("ro.miui.ui.version.name")
            if miui:
                return "MIUI", miui
        elif brand == "samsung":
            oneui = self.adb.get_prop("ro.build.version.oneui")
            if oneui:
                # OneUI vem como número tipo 60001, converter para 6.0.1
                try:
                    version = int(oneui)
                    major = version // 10000
                    minor = (version % 10000) // 100
                    patch = version % 100
                    return "One UI", f"{major}.{minor}.{patch}"
                except ValueError:
                    return "One UI", oneui
        elif brand in ("oppo", "realme", "oneplus"):
            coloros = self.adb.get_prop("ro.build.version.opporom")
            if coloros:
                return "ColorOS/OxygenOS", coloros
        elif brand == "vivo":
            funtouch = self.adb.get_prop("ro.vivo.os.version")
            if funtouch:
                return "FuntouchOS/OriginOS", funtouch
        elif brand == "huawei":
            emui = self.adb.get_prop("ro.build.version.emui")
            if emui:
                return "EMUI/HarmonyOS", emui

        return "", ""
