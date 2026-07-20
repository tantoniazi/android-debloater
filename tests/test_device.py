"""Testes básicos do módulo device."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.device import BRAND_MAPPING, BRAND_DISPLAY_NAMES, DeviceInfo


def test_brand_mapping_has_common_brands():
    """Verifica se as marcas principais estão mapeadas."""
    assert "xiaomi" in BRAND_MAPPING
    assert "samsung" in BRAND_MAPPING
    assert "motorola" in BRAND_MAPPING
    assert "google" in BRAND_MAPPING


def test_poco_maps_to_xiaomi():
    """Verifica se sub-marcas mapeiam corretamente."""
    assert BRAND_MAPPING["poco"] == "xiaomi"
    assert BRAND_MAPPING["redmi"] == "xiaomi"


def test_lenovo_maps_to_motorola():
    """Lenovo compra Motorola, mesmos bloatwares."""
    assert BRAND_MAPPING["lenovo"] == "motorola"


def test_all_brands_have_display_names():
    """Todos os brand keys devem ter display name."""
    for _, brand in BRAND_MAPPING.items():
        assert brand in BRAND_DISPLAY_NAMES or brand == "unknown"


def test_device_info_defaults():
    """DeviceInfo deve ter defaults válidos."""
    info = DeviceInfo()
    assert info.brand == ""
    assert info.total_packages == 0
    assert isinstance(info.to_dict(), dict)


if __name__ == "__main__":
    test_brand_mapping_has_common_brands()
    test_poco_maps_to_xiaomi()
    test_lenovo_maps_to_motorola()
    test_all_brands_have_display_names()
    test_device_info_defaults()
    print("✓ Todos os testes passaram!")
