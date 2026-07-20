# ❓ FAQ e Troubleshooting

## Perguntas Gerais

### É seguro usar essa ferramenta?

**Sim.** A ferramenta:
- Não requer root
- Usa apenas comandos ADB oficiais do Google
- Tem lista de proteção de packages críticos
- Faz backup automático antes de qualquer remoção
- Permite restauração completa

O comando `pm uninstall --user 0` remove o package apenas para o usuário 0 (padrão), o package continua no sistema e pode ser restaurado.

### Vou perder minha garantia?

**Não.** Não requer root ou desbloqueio de bootloader. Você pode fazer factory reset a qualquer momento e voltar ao estado original.

### Vou "brickar" meu telefone?

**Não.** Não modifica o sistema base. Se algo der errado:
1. Restaure com `--restore`
2. Ou faça factory reset

### Quanto espaço economizo?

Depende do dispositivo, mas geralmente:
- **Xiaomi/MIUI**: 500 MB a 2 GB
- **Samsung/OneUI**: 300 MB a 1.5 GB
- **Motorola**: 200 MB a 800 MB

### Melhora a bateria?

**Sim.** Menos apps em background = mais bateria.

### Melhora a performance?

**Sim.** Menos serviços rodando = menos RAM/CPU usados.

---

## Perguntas Técnicas

### Meu telefone não é detectado

```bash
# 1. Verifique se ADB reconhece
adb devices

# 2. Se aparecer "unauthorized"
# → Autorize no telefone quando aparecer o prompt

# 3. Se não aparecer nada
adb kill-server
adb start-server
adb devices

# 4. Tente outro cabo USB (alguns são só para carga)
```

### "unauthorized" persistente

1. Vá em Configurações → Opções do desenvolvedor
2. Toque em "Revogar autorizações de depuração USB"
3. Desconecte e reconecte
4. Autorize novamente

### Marca não suportada

A marca aparece como "unknown"? Contribua!
- Veja [BRANDS.md](BRANDS.md)
- Adicione um JSON em `data/brands/`
- Envie um PR

### Package X não foi removido

Possíveis razões:
1. **Package protegido pelo sistema** - tentar disable ao invés de uninstall
2. **Package essencial** - está na lista `critical.json`
3. **Permissão negada** - alguns packages têm proteção especial

Verifique o log detalhado:
```bash
python debloater.py -v
```

### Como reinstalar depois?

Três formas:
1. Via ferramenta: `python debloater.py --restore`
2. Via Google Play Store (para apps públicos)
3. Via ADB: `adb shell cmd package install-existing com.pkg.aqui`

### Anúncio ainda aparece após remoção

Alguns anúncios estão em partes do sistema que não são packages separados. Verifique as **recomendações manuais** que aparecem ao fim da execução.

Principalmente:
- MIUI: Configurações → Privacidade → Serviços de anúncios → OFF
- Samsung: Configurações → Google → Anúncios → Desativar personalização

### Após remover, um app do sistema quebrou

Restaure imediatamente:
```bash
python debloater.py --restore
```

Se persistir, faça factory reset.

---

## Problemas Comuns

### Erro: "Command not found: adb"

Instale ADB (veja [INSTALL.md](INSTALL.md)).

### Erro: "ModuleNotFoundError: No module named 'rich'"

```bash
pip install -r requirements.txt
```

### Timeout ao processar packages

Alguns dispositivos são mais lentos. Isso é normal.

Se persistir:
```bash
adb kill-server && adb start-server
```

### Script trava sem output

- Verifique se o USB não desconectou
- Verifique se a tela do telefone não bloqueou (algumas ações precisam do telefone desbloqueado)

### Após remoção, ao reiniciar, apareceram alguns apps de volta

Alguns fabricantes têm mecanismos que reinstalam apps do sistema durante atualizações. Isso é normal, execute o debloater novamente.

---

## Contato

- 🐛 Bugs: [Issues](https://github.com/tantoniazi/android-debloater/issues)
- 💬 Discussões: [Discussions](https://github.com/tantoniazi/android-debloater/discussions)
- ⭐ Gostou? Dê uma star!
