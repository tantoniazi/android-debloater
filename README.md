# 📱 Android Debloater Universal

> Ferramenta poderosa e cross-brand para remover bloatware e desativar anúncios em qualquer dispositivo Android.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey.svg)]()
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/tantoniazi/android-debloater/pulls)

## ✨ Características

- 🔍 **Detecção automática** de marca e modelo (Xiaomi, Samsung, Motorola, Realme, OnePlus, Oppo, Vivo, Huawei, Google)
- 🗄️ **Base de dados abrangente** de bloatware por marca (100+ apps mapeados)
- 🚫 **Anti-anúncios inteligente** - detecta e remove serviços de ads/tracking
- 🛡️ **Proteção de sistema** - jamais remove apps críticos
- 💾 **Backup automático** antes de qualquer remoção
- 🔄 **Restauração completa** de packages removidos
- 🎨 **Interface interativa** rica no terminal (Rich)
- 📊 **Relatórios detalhados** em JSON/HTML
- 🌐 **Cross-platform** - Linux, macOS e Windows
- 🔒 **Seguro** - usa `pm uninstall --user 0` (reversível, sem root)

## 🎯 Marcas Suportadas

| Marca | Bloatware | Ads/Tracking | Status |
|-------|-----------|--------------|--------|
| 🟠 Xiaomi/Poco/Redmi | ✅ 45+ | ✅ MSA, MiPicks, Glance | Completo |
| 🔵 Samsung | ✅ 40+ | ✅ Samsung Ads | Completo |
| 🔴 Motorola | ✅ 20+ | ✅ | Completo |
| 🟡 Realme/Oppo | ✅ 30+ | ✅ ColorOS Ads | Completo |
| 🟢 OnePlus | ✅ 25+ | ✅ | Completo |
| 🟣 Vivo | ✅ 20+ | ✅ | Completo |
| 🟤 Huawei | ✅ 15+ | ✅ | Beta |
| ⚪ Google Pixel | ✅ 10+ | ✅ | Completo |
| 🌐 Comum (todos) | ✅ Facebook, Netflix, etc. | ✅ | Completo |

## 🚀 Instalação Rápida

### Pré-requisitos

- **Python 3.8+**
- **ADB** (Android Debug Bridge)
- Cabo USB e telefone com **Depuração USB** ativada

### Passo 1: Instalar ADB

<details>
<summary><b>Linux (Debian/Ubuntu)</b></summary>

```bash
sudo apt install android-tools-adb
```
</details>

<details>
<summary><b>Linux (Arch/Manjaro)</b></summary>

```bash
sudo pacman -S android-tools
```
</details>

<details>
<summary><b>macOS</b></summary>

```bash
brew install android-platform-tools
```
</details>

<details>
<summary><b>Windows</b></summary>

Baixe: [SDK Platform Tools](https://developer.android.com/tools/releases/platform-tools)  
Extraia e adicione ao PATH do sistema.
</details>

### Passo 2: Clonar e instalar

```bash
git clone https://github.com/tantoniazi/android-debloater.git
cd android-debloater
pip install -r requirements.txt
```

Ou use o script automatizado:

```bash
./scripts/install.sh
```

### Passo 3: Preparar o telefone

1. **Ativar Modo Desenvolvedor:**
   - `Configurações` → `Sobre o telefone` → Tocar 7x em `Número da compilação`

2. **Ativar Depuração USB:**
   - `Configurações` → `Opções do desenvolvedor` → `Depuração USB` ✅

3. **Conectar via USB** e autorizar o computador no prompt do telefone

## 💻 Uso

### Modo Interativo (Recomendado)

```bash
python debloater.py
```

### Modo Linha de Comando

```bash
# Só scanear e mostrar o que existe (não remove nada)
python debloater.py --scan

# Remover apenas serviços de anúncios
python debloater.py --category ads --auto-confirm

# Remover categorias específicas
python debloater.py --category ads,bloatware,tracking

# Restaurar tudo que foi removido na última sessão
python debloater.py --restore

# Salvar relatório
python debloater.py --report reports/relatorio.json

# Modo verbose
python debloater.py -v
```

### Screenshots

```
╔══════════════════════════════════════════════════════════╗
║        📱 ANDROID DEBLOATER UNIVERSAL v1.0              ║
╚══════════════════════════════════════════════════════════╝

✓ ADB v34.0.5 detectado
✓ Dispositivo conectado: 2201117PG

┌─ Informações do Dispositivo ─────────────────────────────┐
│ Marca:     Xiaomi                                        │
│ Modelo:    23090RA98G (Poco X7 Pro)                     │
│ Android:   16                                            │
│ HyperOS:   OS2.0.4.0                                     │
└──────────────────────────────────────────────────────────┘

🔍 Escaneando 474 packages instalados...

┌─ Bloatware Detectado ────────────────────────────────────┐
│ 🚫 Anúncios/Tracking:    12 packages                     │
│ 🗑️  Bloatware Xiaomi:    28 packages                     │
│ 🌐 Bloatware Google:      6 packages                     │
│ 📱 Terceiros:              4 packages                     │
└──────────────────────────────────────────────────────────┘
```

## 📚 Documentação

- [Instalação Detalhada](docs/INSTALL.md)
- [Guia de Uso](docs/USAGE.md)
- [Como Contribuir](docs/CONTRIBUTING.md)
- [Adicionar Nova Marca](docs/BRANDS.md)
- [FAQ e Troubleshooting](docs/FAQ.md)

## 🔒 Segurança

- ✅ **Não requer root** - usa comandos ADB padrão
- ✅ **Reversível** - packages podem ser restaurados
- ✅ **Backup automático** antes de cada operação
- ✅ **Lista de proteção** - apps críticos jamais são tocados
- ✅ **Confirmação obrigatória** antes de qualquer alteração

## 🤝 Contribuindo

Contribuições são muito bem-vindas! Este projeto é comunidade-driven.

**Formas de contribuir:**

1. 🐛 Reportar bugs em [Issues](https://github.com/tantoniazi/android-debloater/issues)
2. 📱 Adicionar bloatware de outras marcas → [BRANDS.md](docs/BRANDS.md)
3. 🌍 Traduzir a interface
4. 💻 Melhorar o código
5. 📖 Melhorar a documentação

Veja [CONTRIBUTING.md](docs/CONTRIBUTING.md) para detalhes.

## ⚠️ Aviso

Este software é fornecido **"como está"**. Use por sua conta e risco. Embora seja seguro (não requer root e é reversível), sempre faça backup dos dados do seu telefone antes de usar. Os autores não se responsabilizam por qualquer problema causado pelo uso desta ferramenta.

## 📜 Licença

MIT License - veja [LICENSE](LICENSE) para detalhes.

## 🌟 Star History

Se este projeto foi útil, considere dar uma ⭐!

## 🙏 Créditos

Inspirado por:
- [Universal Android Debloater](https://github.com/0x192/universal-android-debloater)
- Comunidade [XDA Developers](https://xdaforums.com/)
- Todos os contribuidores que reportam packages e testam

---

Feito com ❤️ e ☕ por [@tantoniazi](https://github.com/tantoniazi)
