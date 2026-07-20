# 🤝 Contribuindo

Obrigado por querer contribuir! Este projeto é 100% dirigido pela comunidade.

## Formas de Contribuir

### 🐛 Reportar Bugs

Abra uma [issue](https://github.com/tantoniazi/android-debloater/issues) com:
- Marca e modelo do telefone
- Versão do Android
- Comando exato que causou o problema
- Log completo (`python debloater.py -v`)
- Screenshot se aplicável

### 📱 Adicionar Bloatware

Veja [BRANDS.md](BRANDS.md) para adicionar sua marca ou novos packages.

### 💻 Melhorias de Código

1. Fork o repositório
2. Crie uma branch: `git checkout -b feature/minha-feature`
3. Commit: `git commit -m 'feat: adiciona X'`
4. Push: `git push origin feature/minha-feature`
5. Abra um PR

### 📖 Documentação

Melhorias em docs são super bem-vindas. Todos os arquivos estão em `docs/`.

### 🌍 Traduções

Para traduzir a UI:
1. Copie strings de `src/ui.py`
2. Crie um sistema i18n (contribuição bem-vinda!)

## Padrões de Código

- Python 3.8+
- Type hints quando possível
- Docstrings em português (comentários de código também)
- Sem dependências desnecessárias

## Testando

```bash
# Executar testes
python -m pytest tests/

# Verificar scan em modo dry-run
python debloater.py --scan
```

## Convenção de Commits

Use [Conventional Commits](https://conventionalcommits.org):

- `feat:` nova feature
- `fix:` bug fix
- `docs:` mudanças em docs
- `refactor:` refactoring
- `test:` testes
- `chore:` tarefas gerais

Exemplos:
- `feat: adiciona suporte a marca ASUS`
- `fix: corrige timeout no scan de packages`
- `docs: atualiza INSTALL.md com passos para Windows`

## Código de Conduta

Seja respeitoso e construtivo. Este é um espaço colaborativo.
