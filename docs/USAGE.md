# 📖 Guia de Uso

## Modos de Uso

### 1. Modo Interativo (Recomendado)

```bash
python debloater.py
```

O script vai:
1. Detectar seu dispositivo automaticamente
2. Escanear packages instalados
3. Mostrar bloatware detectado por categoria
4. Perguntar o que remover
5. Fazer backup automático
6. Remover packages selecionados
7. Mostrar recomendações manuais

### 2. Modo Scan (Só Análise)

```bash
python debloater.py --scan
```

Analisa o telefone **sem remover nada**. Ideal para primeira execução.

### 3. Modo Automático

```bash
# Remove apenas anúncios (mais seguro)
python debloater.py --category ads --auto-confirm

# Remove anúncios + tracking
python debloater.py --category ads,tracking --auto-confirm

# Remove tudo
python debloater.py --category ads,tracking,bloatware,google,thirdparty --auto-confirm
```

### 4. Restaurar Packages

```bash
# Restaura do backup mais recente
python debloater.py --restore

# Restaura de backup específico
python debloater.py --restore-file backups/backup_XXX_20260120_143022.json
```

### 5. Gerar Relatório

```bash
python debloater.py --report meu_relatorio.json
```

---

## Categorias

| Categoria | O Que Contém | Segurança |
|-----------|--------------|-----------|
| `ads` | Serviços de anúncios (MSA, MiPicks, Glance, etc.) | ✅ Muito seguro |
| `tracking` | Trackers, analytics, telemetria | ✅ Muito seguro |
| `bloatware` | Apps pré-instalados desnecessários da marca | ⚠️ Alguns podem ser úteis |
| `google` | Apps do Google (YouTube, Docs, etc.) | ⚠️ Cuidado com Google Play Services |
| `thirdparty` | Apps de terceiros (Facebook, Netflix, etc.) | ✅ Seguro (reinstalável na Play Store) |

---

## Níveis de Severidade

Cada package tem um nível de severidade:

- **safe** 🟢 - Remoção completamente segura
- **moderate** 🟡 - Remoção pode afetar alguma funcionalidade
- **risky** 🔴 - Remoção pode causar problemas (avaliar com cuidado)

---

## Backup e Restore

### Como Funciona o Backup

Antes de qualquer remoção, o script:
1. Cria arquivo JSON em `backups/backup_<device_id>_<timestamp>.json`
2. Registra todos os packages que serão processados
3. Salva informações do dispositivo

### Restaurar

O script tenta duas estratégias:
1. **Reinstalar** (`cmd package install-existing`) - se foi desinstalado
2. **Reativar** (`pm enable`) - se foi desativado

### Localização dos Backups

```
android-debloater/
├── backups/
│   ├── backup_2201117PG_20260120_143022.json  ← mais recente
│   ├── backup_2201117PG_20260119_101533.json
│   └── ...
```

---

## Exemplos Práticos

### Cenário 1: Remover só os anúncios (o essencial)

```bash
python debloater.py --category ads
```

Remove os principais causadores de anúncios sem tocar em nada mais.

### Cenário 2: Debloat completo de um Poco recém-comprado

```bash
# 1. Ver o que vai ser removido
python debloater.py --scan --report scan_inicial.json

# 2. Executar modo interativo e escolher categorias
python debloater.py

# 3. Salvar relatório
python debloater.py --report resultado.json
```

### Cenário 3: Reverter tudo

```bash
python debloater.py --restore
```

### Cenário 4: Rodar em CI/automatização

```bash
python debloater.py \
  --category ads,tracking \
  --auto-confirm \
  --report ci-report.json
```

---

## Estrutura de Relatórios

### Relatório de Scan (`--scan --report`)

```json
{
  "device": {
    "brand": "xiaomi",
    "model": "23090RA98G",
    "android_version": "16",
    "os_variant": "HyperOS"
  },
  "installed_count": 474,
  "total_detected": 52,
  "detected": {
    "ads": [
      {
        "id": "com.miui.msa.global",
        "name": "MSA",
        "description": "..."
      }
    ]
  }
}
```

### Relatório de Remoção (`--report`)

```json
{
  "started_at": "2026-01-20T14:30:22",
  "finished_at": "2026-01-20T14:32:15",
  "backup_file": "backups/backup_xxx.json",
  "total": 45,
  "success_count": 43,
  "removed": [...],
  "disabled": [...],
  "failed": [...]
}
```

---

## Dicas

1. **Sempre execute `--scan` primeiro** para entender o que existe no seu telefone
2. **Comece pela categoria `ads`** - é a mais impactante e mais segura
3. **Faça um backup do telefone** antes de operações grandes (via Google/fabricante)
4. **Reinicie o telefone** após a remoção para aplicar todas as mudanças
5. **Guarde os arquivos de backup** - eles permitem restauração completa
