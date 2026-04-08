# Guia Definitivo do Pre-commit para Projetos Python

## O que é o pre-commit?
O `pre-commit` é uma ferramenta que atua como um "segurança" antes que você consiga fazer um commit no seu código. Ele roda verificações automáticas (chamadas de *hooks*) nos arquivos que você alterou para garantir que o código está formatado corretamente, não tem espaços em branco desnecessários, e segue os padrões de qualidade da equipe.

Se algo estiver errado, ele bloqueia o commit e até tenta consertar o arquivo para você!

---

## Passo a Passo de Instalação 🚀

Este guia assume que você está usando o `uv` como gerenciador de dependências, mas os conceitos se aplicam ao `pip` também.

### Passo 1: Instalar o pacote
Primeiro, adicione o `pre-commit` nas dependências de desenvolvimento do seu projeto:

```bash
uv add pre-commit --dev
```
*(Se estiver usando pip: `pip install pre-commit`)*

### Passo 2: Criar o arquivo de configuração
Na raiz do seu projeto (na mesma pasta do seu `.git`), crie um arquivo chamado `.pre-commit-config.yaml`.

O pre-commit vai ler este arquivo para saber *quais* verificações ele deve rodar. Aqui está um exemplo excelente que usa as ferramentas padrão + Ruff (um linter e formatador super rápido):

```yaml
repos:
  # Hooks básicos e essenciais
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0 # Use sempre tags de versão recentes
    hooks:
      - id: trailing-whitespace       # Remove espaços sobrando no final da linha
      - id: end-of-file-fixer         # Garante que todo arquivo termina com uma linha vazia (padrão POSIX)
      - id: check-yaml                # Verifica se seus arquivos YAML (como este) estão com a sintaxe certa
      - id: check-added-large-files   # Evita que você commite arquivos gigantes sem querer

  # Ruff: Linter e Formatador moderno e ultra-rápido para Python
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.3.3
    hooks:
      - id: ruff
        args: [ --fix ]               # Tenta corrigir os problemas de linting automaticamente
      - id: ruff-format               # Formata o código (substitui o Black)
```

### Passo 3: Ativar (Instalar) os Hooks no Git
Este é o passo que **todo mundo esquece**! Ter o pacote instalado e o arquivo de configuração não faz nada se o Git não souber que eles existem.

Rode o seguinte comando no terminal (na raiz do projeto):

```bash
uv run pre-commit install
```
Aparecerá uma mensagem como: `pre-commit installed at .git\hooks\pre-commit`

### Passo 4: Rodar em todos os arquivos pela primeira vez (Recomendado)
Normalmente, o `pre-commit` só verifica os arquivos que você modificou (os que estão no `git status` para entrar no commit). Mas, quando instalamos pela primeira vez num projeto que já tem código, é bom dar uma "limpada" na casa toda:

```bash
uv run pre-commit run --all-files
```

O pre-commit vai baixar as ferramentas necessárias e rodar em todo o seu projeto de uma vez!

---

## E no dia a dia? Como funciona?

No dia a dia, você **não precisa rodar nada manualmente**. Você vai trabalhar normalmente:

1. Edite seus arquivos.
2. Faça `git add .` (ou adicione os arquivos específicos).
3. Faça o `git commit -m "Minha alteração"`.

**Nesse exato momento**, o `pre-commit` entra em ação. Podem acontecer três coisas:

*   🟢 **Tudo Passou (Passed):** Seu código estava perfeito e o seu commit foi criado com sucesso.
*   🟡 **Falhou e Consertou (Failed / Files were modified):** O pre-commit encontrou problemas (ex: faltou uma linha no final) e consertou para você. **O seu commit foi bloqueado**. Para prosseguir, basta dar `git add .` novamente nos arquivos que ele corrigiu, e rodar o `git commit` de novo.
*   🔴 **Falhou e NÃO Consertou (Failed):** Ele encontrou um problema que ele não sabe resolver sozinho (ex: um erro de sintaxe Python bizarro). Ele vai mostrar qual arquivo deu problema e em qual linha. Você deve abrir o arquivo, arrumar o erro manualmente, fazer `git add`, e commitar de novo.

## Dica Pro: Como pular o pre-commit temporariamente?
Se você estiver numa emergência absoluta e precisar fazer um commit mesmo com o código falhando (não recomendado!), você pode adicionar a tag `--no-verify`:

```bash
git commit -m "WIP: Socorro" --no-verify
```
*(Mas os sêniors vão saber! 👀)*
