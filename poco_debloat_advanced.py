#!/usr/bin/env python3
"""
Debloater avançado para Poco Phone X7 Pro
Permite seleção interativa de apps para remover
"""

import subprocess
import sys
from typing import List, Set

class PocoDebloater:
    def __init__(self):
        self.device_connected = False
        self.installed_packages = set()
        
    def check_adb(self) -> bool:
        """Verifica se ADB está instalado"""
        try:
            subprocess.run(['adb', '--version'], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def get_devices(self) -> List[str]:
        """Lista dispositivos conectados"""
        try:
            result = subprocess.run(['adb', 'devices'], 
                                  capture_output=True, 
                                  text=True, 
                                  check=True)
            lines = result.stdout.strip().split('\n')[1:]  # Skip header
            devices = [line.split()[0] for line in lines if line.strip() and 'device' in line]
            return devices
        except subprocess.CalledProcessError:
            return []
    
    def get_installed_packages(self) -> Set[str]:
        """Obtém lista de packages instalados"""
        try:
            result = subprocess.run(['adb', 'shell', 'pm', 'list', 'packages'],
                                  capture_output=True,
                                  text=True,
                                  check=True)
            packages = set()
            for line in result.stdout.strip().split('\n'):
                if line.startswith('package:'):
                    packages.add(line.replace('package:', ''))
            return packages
        except subprocess.CalledProcessError as e:
            print(f"❌ Erro ao listar packages: {e}")
            return set()
    
    def uninstall_package(self, package: str) -> bool:
        """Desinstala um package"""
        try:
            subprocess.run(['adb', 'shell', 'pm', 'uninstall', '--user', '0', package],
                         capture_output=True,
                         check=True,
                         timeout=30)
            return True
        except subprocess.CalledProcessError:
            return False
    
    def run(self):
        """Executa o debloater"""
        print("╔════════════════════════════════════╗")
        print("║  Poco Phone X7 Pro - Debloater    ║")
        print("╚════════════════════════════════════╝\n")
        
        # Verificar ADB
        if not self.check_adb():
            print("❌ ADB não encontrado!")
            print("Instale Android SDK Platform Tools")
            sys.exit(1)
        
        print("✓ ADB encontrado\n")
        
        # Listar dispositivos
        devices = self.get_devices()
        if not devices:
            print("❌ Nenhum dispositivo conectado!")
            print("1. Conecte o telefone via USB")
            print("2. Habilite 'Depuração USB' em Configurações")
            print("3. Autorize a conexão")
            sys.exit(1)
        
        print(f"✓ Dispositivo conectado: {devices[0]}\n")
        
        # Obter packages instalados
        print("Obtendo lista de packages instalados...")
        self.installed_packages = self.get_installed_packages()
        print(f"✓ {len(self.installed_packages)} packages encontrados\n")
        
        # Agrupar bloatware por categoria
        bloatware_categories = {
            "MIUI/Xiaomi": [
                ("com.xiaomi.joyose", "Xiaomi Joy"),
                ("com.miui.analytics", "Analytics"),
                ("com.miui.contentcenter", "Content Center"),
                ("com.miui.weather2", "Clima MIUI"),
                ("com.miui.backup", "Backup"),
                ("com.xiaomi.scanner", "Scanner"),
                ("com.xiaomi.touch", "Toque Xiaomi"),
                ("com.xiaomi.xmsfkeeper", "Gerenciador de Limpeza"),
                ("com.miui.securitycenter", "Centro de Segurança"),
            ],
            "Google Apps": [
                ("com.google.android.youtube", "YouTube"),
                ("com.google.android.apps.docs", "Google Docs"),
                ("com.google.android.apps.sheets", "Google Sheets"),
                ("com.google.android.apps.slides", "Google Slides"),
                ("com.google.android.apps.mediashell", "Google Play Filmes"),
                ("com.google.android.apps.books", "Google Livros"),
                ("com.google.android.apps.maps", "Google Maps"),
            ],
            "Redes Sociais": [
                ("com.facebook.system", "Facebook Services"),
                ("com.facebook.appmanager", "Facebook AppManager"),
            ],
            "Microsoft": [
                ("com.microsoft.office.outlook", "Outlook"),
                ("com.microsoft.skydrive", "OneDrive"),
            ],
            "Outros": [
                ("com.opera.browser", "Opera Browser"),
                ("com.alibaba.android.rimet", "DingTalk"),
            ]
        }
        
        # Mostrar menu interativo
        selected = []
        for category, apps in bloatware_categories.items():
            available = [(pkg, name) for pkg, name in apps if pkg in self.installed_packages]
            
            if not available:
                continue
            
            print(f"\n{category}:")
            for i, (pkg, name) in enumerate(available, 1):
                print(f"  {i}. {name} ({pkg})")
            
            print(f"  Remover todos? (s/n): ", end="", flush=True)
            if input().lower() == 's':
                selected.extend([pkg for pkg, _ in available])
        
        if not selected:
            print("\nNenhum app selecionado.")
            sys.exit(0)
        
        # Confirmar
        print(f"\n{len(selected)} apps serão removidos:")
        for pkg in selected:
            print(f"  - {pkg}")
        
        print("\nContinuar? (s/n): ", end="", flush=True)
        if input().lower() != 's':
            print("Cancelado.")
            sys.exit(0)
        
        # Desinstalar
        print("\nRemovendo packages...\n")
        removidos = 0
        falhados = 0
        
        for pkg in selected:
            print(f"Removendo {pkg}...", end=" ", flush=True)
            if self.uninstall_package(pkg):
                print("✓")
                removidos += 1
            else:
                print("✗")
                falhados += 1
        
        print(f"\n✓ Processo concluído!")
        print(f"  Removidos: {removidos}")
        print(f"  Falhados: {falhados}")

if __name__ == "__main__":
    debloater = PocoDebloater()
    debloater.run()
