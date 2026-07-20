# 📱 Adicionando Suporte a Novas Marcas

Quer contribuir com sua marca? É simples!

## Estrutura de um Arquivo de Marca

Cada marca tem seu próprio arquivo em `data/brands/<marca>.json`:

```json
{
  "brand": "novamarca",
  "display_name": "Nova Marca",
  "os_variants": ["OS1", "OS2"],
  "last_updated": "2026-01",
  "packages": [
    {
      "id": "com.novamarca.bloatware",
      "name": "Nome do App",
      "description": "Descrição breve do que faz",
      "category": "ads",
      "severity": "safe"
    }
  ]
}
```

## Campos Obrigatórios

| Campo | Descrição |
|-------|-----------|
| `id` | Package ID (ex: `com.marca.app`) |
| `name` | Nome amigável do app |
| `category` | Uma de: `ads`, `tracking`, `bloatware`, `google`, `thirdparty` |

## Campos Opcionais

| Campo | Descrição | Padrão |
|-------|-----------|--------|
| `description` | Explicação do que faz | "" |
| `severity` | `safe`, `moderate`, `risky` | `safe` |

## Como Descobrir Packages do Seu Telefone

### 1. Listar todos os packages

```bash
adb shell pm list packages
```

### 2. Filtrar por marca

```bash
# Xiaomi
adb shell pm list packages | grep -i "xiaomi\|miui"

# Samsung
adb shell pm list packages | grep -i "samsung"

# Motorola
adb shell pm list packages | grep -i "motorola\|moto"
```

### 3. Ver info de um package específico

```bash
adb shell dumpsys package com.exemplo.pkg | head -30
```

### 4. Ver apps do usuário vs sistema

```bash
# Apps do usuário (instalados pelo usuário)
adb shell pm list packages -3

# Apps de sistema
adb shell pm list packages -s
```

## Adicionando Nova Marca — Passo a Passo

### 1. Fork do repositório

```bash
git clone https://github.com/SEU_USUARIO/android-debloater.git
cd android-debloater
```

### 2. Criar o arquivo da marca

```bash
cp data/brands/unknown.json data/brands/novamarca.json
```

### 3. Editar mapeamento em `src/device.py`

Adicione sua marca em `BRAND_MAPPING`:

```python
BRAND_MAPPING = {
    ...
    "novamarca": "novamarca",
}

BRAND_DISPLAY_NAMES = {
    ...
    "novamarca": "Nova Marca",
}
```

### 4. Preencher packages

Use as ferramentas acima para descobrir bloatware do seu dispositivo e adicionar ao JSON.

### 5. Testar

```bash
python debloater.py --scan
```

Verifique se os packages estão sendo detectados.

### 6. Enviar PR

```bash
git add data/brands/novamarca.json src/device.py
git commit -m "feat: adiciona suporte a Nova Marca"
git push origin main
```

Abra um Pull Request no GitHub!

## Marcas Suportadas Atualmente

- ✅ Xiaomi/Redmi/Poco (`xiaomi.json`)
- ✅ Samsung (`samsung.json`)
- ✅ Motorola/Lenovo (`motorola.json`)
- ✅ Realme (`realme.json`)
- ✅ Oppo (`oppo.json`)
- ✅ OnePlus (`oneplus.json`)
- ✅ Vivo/iQOO (`vivo.json`)
- ✅ Huawei/Honor (`huawei.json`)
- ✅ Google Pixel (`google.json`)

## Marcas Sendo Buscadas

- ⏳ ASUS (`asus.json`)
- ⏳ Sony Xperia (`sony.json`)
- ⏳ Nokia (`nokia.json`)
- ⏳ LG (`lg.json`)
- ⏳ TCL (`tcl.json`)
- ⏳ Nothing Phone

## Categorização de Packages

### 🚫 `ads` — Serviços de Anúncios
Apps que **causam ou exibem anúncios**:
- Serviços de MSA (Mi Ad Service)
- Push notification services usados para ads
- Content recommenders
- Lock screen ads (Glance)
- App stores com ads agressivos

### 👁️ `tracking` — Trackers
Apps que **coletam e enviam dados**:
- Analytics services
- Telemetry
- User experience programs
- Location providers proprietários

### 🗑️ `bloatware` — Apps Inúteis
Apps **pré-instalados que substituem alternativas melhores**:
- File managers proprietários
- Calendários da marca
- Apps de música/vídeo próprios
- Assistentes de voz proprietários
- Themes stores

### 🌐 `google` — Google Apps
Apps do Google que **podem ser removidos**:
- YouTube, Google Docs/Sheets/Slides
- Google Photos, Podcasts, News
- **⚠️ NUNCA** liste `com.google.android.gms` (crítico!)

### 📱 `thirdparty` — Terceiros
Apps de **empresas terceiras pré-instalados**:
- Facebook Services
- Netflix, Spotify
- Microsoft Outlook, OneDrive
- Amazon apps
