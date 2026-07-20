#!/bin/bash

# Android Debloater - Instalador Automático
# Detecta OS e instala dependências

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

echo -e "${CYAN}${BOLD}"
cat << "EOF"
╔══════════════════════════════════════════════════╗
║   📱 Android Debloater - Instalador Automático  ║
╚══════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

log() { echo -e "${CYAN}▶${NC} $1"; }
success() { echo -e "${GREEN}✓${NC} $1"; }
error() { echo -e "${RED}✗${NC} $1"; }
warning() { echo -e "${YELLOW}⚠${NC} $1"; }

# Detectar OS
OS="$(uname -s)"
case "$OS" in
    Linux*)     PLATFORM="linux";;
    Darwin*)    PLATFORM="macos";;
    MINGW*|CYGWIN*|MSYS*) PLATFORM="windows";;
    *)          PLATFORM="unknown";;
esac

log "Sistema detectado: $PLATFORM"

# ────────────────────────────────────────────────
# 1. Verificar Python
# ────────────────────────────────────────────────

log "Verificando Python..."

if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    error "Python não encontrado!"
    echo "Instale Python 3.8+ primeiro:"
    case "$PLATFORM" in
        linux)   echo "  sudo apt install python3 python3-pip (Debian/Ubuntu)";;
        macos)   echo "  brew install python3";;
        windows) echo "  https://www.python.org/downloads/";;
    esac
    exit 1
fi

PYTHON_VERSION=$($PYTHON --version 2>&1 | awk '{print $2}')
success "Python $PYTHON_VERSION encontrado"

# Verificar versão >= 3.8
$PYTHON -c "import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)" || {
    error "Python 3.8+ requerido (você tem $PYTHON_VERSION)"
    exit 1
}

# ────────────────────────────────────────────────
# 2. Verificar ADB
# ────────────────────────────────────────────────

log "Verificando ADB..."

if command -v adb &> /dev/null; then
    ADB_VERSION=$(adb --version | head -n1 | awk '{print $NF}')
    success "ADB $ADB_VERSION encontrado"
else
    warning "ADB não encontrado!"
    echo ""
    echo "Instale ADB primeiro:"
    case "$PLATFORM" in
        linux)
            if command -v apt &> /dev/null; then
                echo "  sudo apt install android-tools-adb"
            elif command -v pacman &> /dev/null; then
                echo "  sudo pacman -S android-tools"
            elif command -v dnf &> /dev/null; then
                echo "  sudo dnf install android-tools"
            fi
            ;;
        macos)   echo "  brew install android-platform-tools";;
        windows) echo "  https://developer.android.com/tools/releases/platform-tools";;
    esac
    echo ""
    read -p "Continuar sem ADB? (você não conseguirá usar o debloater) [s/N]: " CONTINUE
    if [[ ! "$CONTINUE" =~ ^[Ss]$ ]]; then
        exit 1
    fi
fi

# ────────────────────────────────────────────────
# 3. Criar virtual environment (opcional)
# ────────────────────────────────────────────────

echo ""
read -p "Criar virtual environment? (recomendado) [S/n]: " CREATE_VENV
CREATE_VENV=${CREATE_VENV:-s}

if [[ "$CREATE_VENV" =~ ^[Ss]$ ]]; then
    log "Criando virtual environment..."
    $PYTHON -m venv venv
    
    # Ativar venv
    if [[ "$PLATFORM" == "windows" ]]; then
        source venv/Scripts/activate
    else
        source venv/bin/activate
    fi
    
    success "Virtual environment criado e ativado"
    PIP="pip"
else
    PIP="$PYTHON -m pip"
fi

# ────────────────────────────────────────────────
# 4. Instalar dependências
# ────────────────────────────────────────────────

log "Instalando dependências Python..."
$PIP install --upgrade pip > /dev/null 2>&1
$PIP install -r requirements.txt

success "Dependências instaladas"

# ────────────────────────────────────────────────
# 5. Criar diretórios necessários
# ────────────────────────────────────────────────

log "Criando estrutura de diretórios..."
mkdir -p backups logs reports
success "Diretórios criados"

# ────────────────────────────────────────────────
# 6. Tornar debloater executável
# ────────────────────────────────────────────────

chmod +x debloater.py 2>/dev/null || true

# ────────────────────────────────────────────────
# Concluído!
# ────────────────────────────────────────────────

echo ""
echo -e "${GREEN}${BOLD}"
cat << "EOF"
╔══════════════════════════════════════════════════╗
║   ✨ Instalação concluída com sucesso!          ║
╚══════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

echo -e "${CYAN}Para começar:${NC}"

if [[ "$CREATE_VENV" =~ ^[Ss]$ ]]; then
    echo ""
    echo "  # Ativar venv (necessário toda vez que abrir novo terminal)"
    if [[ "$PLATFORM" == "windows" ]]; then
        echo "  source venv/Scripts/activate"
    else
        echo "  source venv/bin/activate"
    fi
fi

echo ""
echo "  # Escanear seu dispositivo"
echo -e "  ${YELLOW}python debloater.py --scan${NC}"
echo ""
echo "  # Modo interativo completo"
echo -e "  ${YELLOW}python debloater.py${NC}"
echo ""
echo "  # Ajuda"
echo -e "  ${YELLOW}python debloater.py --help${NC}"
echo ""

warning "Antes de executar: certifique-se que a Depuração USB está ativada no telefone!"
echo ""
