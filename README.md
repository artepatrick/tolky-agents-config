# tolky-agents-config

Configuração padrão do Claude Code e práticas de desenvolvimento do time Tolky, para trabalhar no Orca.

## O que é

Este repo dá a cada pessoa do time o mesmo jeito de trabalhar com agentes. Ele tem três partes:

- **Regras globais** (`rules/CLAUDE.md`): fluxo de Git da Tolky, commits, PRs, Linear, testes, segredos e quando pedir OK.
- **Plugin `tolky-dev`** (`plugins/tolky-dev`): skills e agentes que o Claude Code instala pelo marketplace deste repo.
- **Modelos de configuração** (`settings.template.json` e `keybindings.json`): modelo, permissões e plugins oficiais.

As regras e as skills estão em inglês, porque o agente lê. As respostas do agente para você saem em português.

## Requisitos

- **Orca** (obrigatório). As regras de orquestração usam os workers do Orca.
- **Claude Code** recente, logado numa conta com modelos Anthropic. O time usa Opus 5.5 e Sonnet 5.5.
- **Codex** no Orca, para o segundo revisor de PR. Sem ele, ou com o Codex no limite de uso, o segundo revisor é o `tolky-dev:revisor` no Sonnet 5.5 (skill `orchestrator`).
- **Git for Windows**. A instalação abaixo só usa PowerShell. O agente roda os comandos das skills no Git Bash, que vem com o Git for Windows.
- **Python 3**, só para as skills `e2e-test` e `lesson`, que rodam scripts. No Windows: `winget install Python.Python.3.12`.
- **Windows nativo** é suportado, sem WSL. A instalação não precisa de Bash, Perl, jq nem links simbólicos.

## Instalação (PowerShell)

1. Instale o Claude Code, se ainda não tem:

   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```

2. Clone este repo numa pasta sua (fora de qualquer outro repo):

   ```powershell
   git clone https://github.com/athos-tolky/tolky-agents-config.git "$env:USERPROFILE\tolky-agents-config"
   ```

3. Copie as regras globais. O comando **não** sobrescreve um `CLAUDE.md` que você já tem:

   ```powershell
   $repo = "$env:USERPROFILE\tolky-agents-config"
   $dir  = "$env:USERPROFILE\.claude"
   New-Item -ItemType Directory -Force $dir | Out-Null
   if (Test-Path "$dir\CLAUDE.md") {
     Write-Warning "Já existe $dir\CLAUDE.md. Junte à mão o conteúdo de $repo\rules\CLAUDE.md."
   } else {
     Copy-Item "$repo\rules\CLAUDE.md" "$dir\CLAUDE.md"
   }
   ```

4. Copie as configurações. De novo, o comando **não** sobrescreve um arquivo que já existe:

   ```powershell
   foreach ($pair in @(@("settings.template.json", "settings.json"), @("keybindings.json", "keybindings.json"))) {
     $src = "$repo\$($pair[0])"; $dst = "$dir\$($pair[1])"
     if (Test-Path $dst) {
       Write-Warning "Já existe $dst. Junte à mão as chaves de $src."
     } else {
       Copy-Item $src $dst
     }
   }
   ```

   **Atenção:** não troque um `settings.json` que já existe pelo modelo. Abra os dois arquivos e copie só as chaves que faltam: `model`, `modelSettings`, `language`, `attribution`, `permissions`, `extraKnownMarketplaces` e `enabledPlugins`. Um JSON quebrado faz o Claude Code ignorar o arquivo.

5. Abra o Claude Code e instale o plugin do time e os plugins oficiais:

   ```text
   /plugin marketplace add athos-tolky/tolky-agents-config
   /plugin install tolky-dev@tolky-agents-config
   /plugin install linear@claude-plugins-official
   /plugin install github@claude-plugins-official
   /plugin install playwright@claude-plugins-official
   /plugin install chrome-devtools-mcp@claude-plugins-official
   ```

6. Feche e abra o Claude Code. Confira com `/plugin` que o `tolky-dev` está ligado, e com `/memory` que o `CLAUDE.md` do usuário aparece.

### Skills privadas da Tolky

As skills do repo privado `tolky-to/tolky-claude-skills` não estão aqui. Quem tem acesso a esse repo adiciona o marketplace dele e instala o plugin:

```text
/plugin marketplace add tolky-to/tolky-claude-skills
/plugin install tolky-skills@tolky
```

## Como atualizar

1. Atualize o marketplace: `claude plugin marketplace update tolky-agents-config`.
2. Atualize o plugin: `claude plugin update tolky-dev@tolky-agents-config`. Depois, feche e abra o Claude Code.
3. Atualize o clone: `git -C "$env:USERPROFILE\tolky-agents-config" pull`.
4. Compare o seu `CLAUDE.md` com o novo `rules\CLAUDE.md` e traga as mudanças. O mesmo vale para o `settings.json`.

## O que vem

**Regras** (`rules/CLAUDE.md`): estilo de resposta (ASD-STE100 + Feynman), fluxo de Git da Tolky (`dev` e `features` antes de `stage` ou `homolog`), commits e PRs, comentários sem referência de task, Linear acompanha o código, OK do usuário antes de merge, push em branch de ambiente, deploy, escrita em banco e segredo, testes só do que o diff afeta, recursos temporários com dono, segredos fora do chat, sem atribuição de IA, orquestração no Orca e modelo por papel.

**Skills** (plugin `tolky-dev`; o nome completo é `tolky-dev:<skill>`):

| Skill | Para quê |
|---|---|
| `orchestrator` | Dividir o trabalho em workers do Orca, duas revisões, pedido de merge, limpeza |
| `pr-approval-message` | Mensagem para o grupo aprovar um PR |
| `e2e-test` | Teste ponta a ponta com login real, sem segredo no chat |
| `design-direction` | Brief visual antes de codar uma tela |
| `design-system` | Cria `DESIGN.md` e `PRODUCT.md` no projeto |
| `design-review` | Prints em 4 larguras e revisão contra o design |
| `design-polish` | Tira a "cara de IA" de uma tela |
| `design-refs` | Biblioteca pessoal de referências de UI |
| `lesson` | Aula em HTML sobre um conceito técnico |

**Agentes** (para workers do Orca): `tolky-dev:implementador` (Opus 5.5), `tolky-dev:mecanico` (Sonnet 5.5) e `tolky-dev:revisor` (Opus 5.5, só leitura). Exemplo: `claude --agent tolky-dev:implementador --effort medium`.

## Limites

- **Não há hooks.** As regras são orientação para o agente. Nada bloqueia sozinho um merge, um deploy ou uma escrita em banco sem OK.
- O que protege essas ações é o modo de permissão do Claude Code (o modelo usa `defaultMode: default`, que pergunta antes) e o cuidado de cada pessoa. Leia cada pedido de permissão antes de aprovar.
- A lista `ask` do modelo cobre só alguns comandos (`git push` para `main`, force push, `gh pr merge`). Ela não cobre todos os jeitos de fazer a mesma coisa.
- O atalho `ctrl+alt+g` do `keybindings.json` abre a visão de agentes do Orca. Em teclado ABNT2, `ctrl+alt` pode agir como `AltGr`. Troque a tecla se ela conflitar.

## Como contribuir

1. Crie uma branch a partir de `main`.
2. Mude o que precisa. Regras e skills em inglês (ASD-STE100), textos para pessoas em português.
3. Rode o lint das skills, se tiver Python: `python tools/skill_lint.py --check` e `python tests/skill_lint_test.py`.
4. Abra um PR para `main`. O CI roda o lint, os testes e a leitura dos JSON.
5. Depois do merge, avise o time para atualizar (seção "Como atualizar").
