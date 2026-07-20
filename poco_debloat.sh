#!/bin/bash

# Script para remover bloatware do Poco Phone X7 Pro
# Requer: ADB instalado e telefone conectado via USB com debug habilitado
# Uso: ./poco_debloat.sh

set -e

echo "=== Debloat Poco Phone X7 Pro ==="
echo ""
echo "IMPORTANTE:"
echo "1. Conecte seu Poco Phone X7 Pro ao PC via USB"
echo "2. Habilite 'Depuração USB' nas configurações do telefone (Configurações > Sobre o telefone > toque em 'Número da compilação' 7x > Opções de desenvolvedor)"
echo "3. Autorize a conexão ADB no telefone"
echo "4. Pressione ENTER para continuar..."
read -p ""

# Verificar se ADB está disponível
if ! command -v adb &> /dev/null; then
    echo "❌ ADB não encontrado. Instale Android SDK Platform Tools."
    exit 1
fi

# Listar dispositivos conectados
echo ""
echo "Dispositivos conectados:"
adb devices

echo ""
read -p "Pressione ENTER se o dispositivo está listado acima..."

# Lista de bloatware comum no Poco Phone X7 Pro (MIUI)
BLOATWARE=(
    # Apps do sistema Xiaomi/Poco
    "com.xiaomi.joyose"                    # Xiaomi Joy
    "com.miui.analytics"                   # Analytics
    "com.miui.contentcenter"               # Content Center
    "com.miui.notes"                       # Notes (opcional)
    "com.miui.weather2"                    # Clima MIUI
    "com.miui.backup"                      # Backup (opcional)
    "com.miui.wmsvc"                       # Serviço Xiaomi
    "com.xiaomi.scanner"                   # Scanner
    "com.xiaomi.calendar"                  # Calendário Xiaomi (opcional)
    "com.xiaomi.touch"                     # Toque Xiaomi
    
    # Google Apps (desinstalar se quiser)
    "com.google.android.apps.docs"         # Google Docs
    "com.google.android.apps.sheets"       # Google Sheets
    "com.google.android.apps.slides"       # Google Slides
    "com.google.android.youtube"           # YouTube
    "com.google.android.apps.maps"         # Google Maps (cuidado!)
    "com.google.android.apps.mediashell"   # Google Play Filmes
    "com.google.android.apps.books"        # Google Livros
    "com.google.android.apps.listening"    # Google Assistente (parcial)
    
    # Facebook
    "com.facebook.system"                  # Facebook Services
    "com.facebook.appmanager"              # Facebook AppManager
    
    # Microsoft
    "com.microsoft.office.outlook"         # Outlook
    "com.microsoft.skydrive"               # OneDrive
    
    # Outros
    "com.opera.browser"                    # Opera Browser
    "com.opera.preload"                    # Opera Preload
    "com.alibaba.android.rimet"            # DingTalk
    "com.sohu.inputmethod.sogou"           # Sogou Input
)

echo ""
echo "=== Apps que serão desinstalados ==="
echo ""
for app in "${BLOATWARE[@]}"; do
    echo "- $app"
done

echo ""
read -p "Deseja continuar? (s/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Ss]$ ]]; then
    echo "Cancelado."
    exit 0
fi

echo ""
echo "=== Iniciando remoção ==="
echo ""

REMOVIDOS=0
FALHADOS=0

for app in "${BLOATWARE[@]}"; do
    # Verificar se o app está instalado
    if adb shell pm list packages | grep -q "^package:$app$"; then
        echo -n "Removendo $app... "
        if adb shell pm uninstall --user 0 "$app" > /dev/null 2>&1; then
            echo "✓"
            ((REMOVIDOS++))
        else
            echo "✗"
            ((FALHADOS++))
        fi
    fi
done

echo ""
echo "=== Resumo ==="
echo "Apps removidos: $REMOVIDOS"
echo "Apps com falha: $FALHADOS"
echo ""
echo "✓ Processo concluído!"
