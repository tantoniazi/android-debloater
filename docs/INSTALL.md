# 📦 Guia de Instalação Detalhado

## Requisitos

- **Python 3.8 ou superior**
- **ADB (Android Debug Bridge)**
- **Cabo USB**
- **Telefone Android** com Depuração USB ativada

---

## 1. Instalar Python

### Linux (Debian/Ubuntu)
```bash
sudo apt update
sudo apt install python3 python3-pip
```

### Linux (Arch/Manjaro)
```bash
sudo pacman -S python python-pip
```

### macOS
```bash
brew install python3
```

### Windows
Baixe em: https://www.python.org/downloads/  
✅ Marque "Add Python to PATH" durante a instalação.

---

## 2. Instalar ADB

### Linux (Debian/Ubuntu)
```bash
sudo apt install android-tools-adb
```

### Linux (Arch/Manjaro)
```bash
sudo pacman -S android-tools
```

### macOS
```bash
brew install android-platform-tools
```

### Windows
1. Baixe SDK Platform Tools em: https://developer.android.com/tools/releases/platform-tools
2. Extraia o zip para `C:\adb`
3. Adicione `C:\adb` ao PATH do sistema:
   - Painel de Controle → Sistema → Configurações Avançadas → Variáveis de Ambiente
   - Editar `Path` → Novo → `C:\adb` → OK

### Verificar instalação
```bash
adb --version
```

---

## 3. Clonar o Repositório

```bash
git clone https://github.com/tantoniazi/android-debloater.git
cd android-debloater
```

---

## 4. Instalar Dependências Python

### Método 1: pip direto
```bash
pip install -r requirements.txt
```

### Método 2: Virtual environment (recomendado)
```bash
python3 -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

### Método 3: Script automatizado
```bash
chmod +x scripts/install.sh
./scripts/install.sh
```

---

## 5. Preparar o Telefone

### 5.1 Ativar Modo Desenvolvedor

1. Vá para **Configurações**
2. **Sobre o telefone**
3. Toque **7 vezes** em "Número da compilação"
4. Aparecerá "Modo desenvolvedor ativado"

### 5.2 Ativar Depuração USB

1. Vá para **Configurações**
2. Procure por **"Opções do desenvolvedor"** (pode estar em Sistema ou Configurações Adicionais)
3. Ative **"Depuração USB"**

### 5.3 Conectar via USB

1. Conecte o telefone ao computador
2. Escolha "Transferência de arquivos" ou "Depuração USB" no modo de conexão
3. Uma janela vai aparecer no telefone perguntando se autoriza a depuração
4. **Autorize** e marque "Sempre permitir deste computador"

### 5.4 Verificar Conexão

```bash
adb devices
```

Você deve ver:
```
List of attached devices
XXXXXXXXXXXXXX device
```

Se aparecer `unauthorized`, autorize novamente no telefone.

---

## 6. Executar

```bash
python debloater.py
```

Ou com modo verbose para debug:
```bash
python debloater.py -v
```

---

## ❓ Troubleshooting

### "adb: command not found"
- ADB não está no PATH. Reinstale seguindo as instruções acima.

### "Nenhum dispositivo conectado"
- Verifique cabo USB (alguns só são para carga)
- Autorize a depuração USB no telefone
- Tente outro cabo/porta USB
- Execute:
  ```bash
  adb kill-server
  adb start-server
  adb devices
  ```

### "unauthorized" no adb devices
- Autorize no telefone quando aparecer o prompt
- Se não aparecer:
  ```bash
  adb kill-server
  adb start-server
  # Desconecte e reconecte o USB
  ```

### "python: command not found" (Linux)
- Use `python3` ao invés de `python`

### Erro instalando `rich`
- Atualize pip: `pip install --upgrade pip`
- Ou instale manualmente: `pip install rich>=13.0.0`

### Windows: "ExecutionPolicy" ao ativar venv
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
