# Debloat Poco Phone X7 Pro

Guia completo para remover bloatware (aplicativos pré-instalados desnecessários) do Poco Phone X7 Pro usando ADB.

## 📋 Pré-requisitos

### 1. Instalar ADB (Android Debug Bridge)

**Linux (Manjaro/Arch):**
```bash
sudo pacman -S android-tools
```

**Linux (Debian/Ubuntu):**
```bash
sudo apt install android-tools-adb
```

**macOS:**
```bash
brew install android-tools
```

**Windows:**
- Baixe em: https://developer.android.com/tools/releases/platform-tools
- Extraia e adicione ao PATH, ou use o caminho completo do executável

### 2. Preparar o telefone

1. **Habilite o modo desenvolvedor:**
   - Vá para **Configurações** → **Sobre o telefone**
   - Toque 7 vezes em **"Número da compilação"**
   - Você verá "Modo de desenvolvedor ativado"

2. **Habilite Depuração USB:**
   - Vá para **Configurações** → **Desenvolvedor**
   - Ative **"Depuração USB"**

3. **Conecte via USB:**
   - Conecte o telefone ao PC via cabo USB
   - Escolha "Transferência de arquivos" ou "Depuração USB"
   - Autorize a conexão no telefone

4. **Verifique a conexão:**
```bash
adb devices
```

Você deve ver algo como:
```
List of attached devices
XXXXXXXXXXXXXX device
```

## 🚀 Uso

### Opção 1: Script Bash (Simples)

```bash
chmod +x poco_debloat.sh
./poco_debloat.sh
```

- Remove uma lista pré-definida de bloatware comum
- Mais rápido e direto
- Ideal para usuários que confiam na lista padrão

### Opção 2: Script Python (Avançado)

```bash
chmod +x poco_debloat_advanced.py
python3 poco_debloat_advanced.py
```

- Interface interativa
- Escolha quais apps remover por categoria
- Mostra apenas apps que estão realmente instalados
- Mais controle sobre o processo

## ⚠️ Avisos Importantes

### NÃO REMOVA ESTES APPS (essenciais):
- `com.android.systemui` - Interface do Sistema
- `com.android.settings` - Configurações
- `com.android.phone` - Discador
- `com.android.contacts` - Contatos
- `com.android.messaging` - Mensagens
- `com.android.gms` - Google Play Services
- `com.miui.home` - Launcher MIUI
- `android.ext.shared` - Bibliotecas compartilhadas

### Cuidado ao remover:
- **Google Maps** - Necessário para navegação
- **Google Play Services** - Causa problemas se removido
- **MIUI Home** - Se removido, instale um launcher alternativo
- Apps de banco - Podem ser necessários

## 📱 Apps Comuns Removidos

### MIUI/Xiaomi
- Xiaomi Joy
- Analytics
- Content Center
- Clima MIUI
- Serviço de Backup
- Scanner
- Gerenciador de Limpeza

### Google Apps
- YouTube
- Google Docs, Sheets, Slides
- Google Play Filmes
- Google Livros
- *(Google Maps e Mapas não inclusos - remova manualmente se quiser)*

### Redes Sociais
- Facebook Services
- Facebook AppManager

### Microsoft
- Outlook
- OneDrive

## 🔙 Se Algo Der Errado

### Reinstalar um app removido:
```bash
adb shell cmd package install-existing com.seu.package.aqui
```

### Restaurar via Google Play:
1. Abra Google Play
2. Vá para **Minha Biblioteca**
3. Procure o app na aba **Biblioteca**
4. Toque em **Instalar**

### Hard Reset (último recurso):
1. Vá para **Configurações** → **Sistema** → **Opções de recuperação**
2. Escolha **Redefinir dados de fábrica**
3. Confirme

## 🛠️ Comandos Úteis ADB

**Listar todos os packages:**
```bash
adb shell pm list packages
```

**Listar apenas packages do usuário (instalados):**
```bash
adb shell pm list packages -3
```

**Listar packages de um app específico:**
```bash
adb shell pm list packages | grep "nome_do_app"
```

**Desinstalar um package específico:**
```bash
adb shell pm uninstall --user 0 com.seu.package.aqui
```

**Obter informações do dispositivo:**
```bash
adb shell getprop ro.build.version.release
```

**Reboot do dispositivo:**
```bash
adb reboot
```

## 💡 Dicas

1. **Faça um backup primeiro:** Use Google Account Sync para sincronizar tudo
2. **Remova gradualmente:** Não remova tudo de uma vez, teste depois
3. **Mantenha Google Play Services:** Necessário para autenticação e muitos apps
4. **Monitor de espaço:** Verifique quanto espaço foi liberado em Configurações
5. **Cache:** Após remover, vá em Configurações → Armazenamento → Lixo para limpar cache

## 📊 Espaço Liberado Estimado

Remover bloatware comum libera aproximadamente:
- 500 MB a 2 GB de espaço
- Melhora performance (menos apps em background)
- Aumenta autonomia de bateria

## 🔗 Referências

- [Android Debug Bridge (ADB) - Google Docs](https://developer.android.com/studio/command-line/adb)
- [MIUI.com](https://www.miui.com)
- [XDA Developers - Poco Phone](https://xda-developers.com)

---

**Última atualização:** 2024
**Compatibilidade:** Poco Phone X7 Pro (MIUI 14+)
