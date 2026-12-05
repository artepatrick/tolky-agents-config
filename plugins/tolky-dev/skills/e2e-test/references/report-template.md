# Report template

Write this text in Portuguese (pt-BR), in the user's response style (ASD-STE100 + Feynman, see the global rules). Replace each `<...>`. Remove a section that has no content, and say in one line why it is empty.

Never put in the report: a password, a token, a cookie value, real personal data from a copied database.

```markdown
## Resultado do teste end to end

<Uma ou duas frases: o que a mudança faz e se ela funciona para cada perfil.>

Forma do teste: <UI + API | só API>. Ambiente: <local, com cópia do banco | sandbox <nome>>.

### <Perfil 1> (`<conta de teste>`)

| # | O que testei | Esperado | Resultado | Evidência |
|---|---|---|---|---|
| 1 | <tela, rota ou endpoint> | <aparece / some / permitido / negado> | ✅ passou / ❌ falhou | <texto visível ou status HTTP> |

### <Perfil 2> (`<conta de teste>`)

| # | O que testei | Esperado | Resultado | Evidência |
|---|---|---|---|---|

### Achados

| # | Achado | Classe | Onde | Causa |
|---|---|---|---|---|
| 1 | <o que acontece> | <causado pela mudança / já existia / ambiente ou configuração / UX pequeno / vazamento no transcript> | `<arquivo:linha>` | <por que acontece> |

### O que mudou em cada sistema externo

| Sistema | Tipo | O que mudou | Como desfazer |
|---|---|---|---|
| <banco local> | local | <registros com prefixo QA-E2E> | <comando> |
| <IdP sandbox> | sandbox | <contas criadas> | <passo ou comando> |

### O que fica

| Item | Por que fica | Como remover |
|---|---|---|

### Scripts para repetir o teste

- Setup dos dados: `<caminho>/setup.jsonl`, roda com `<comando sem senha>`
- Testes: `<caminho>/tests.jsonl`, roda com `<comando sem senha>`

### O que este teste não prova

- <por exemplo: a regra de negação de ações destrutivas, que fica com os testes automatizados do backend>
- <por exemplo: o comportamento em staging ou produção>
```

## QA page

When the user accepts the page, it holds, in Portuguese (pt-BR):

1. **Objetivo:** what the change does, in one paragraph.
2. **Contas de teste:** profile, login (email), permissions. No password. Write "a senha está com <responsável>".
3. **Preparação:** how to create the data (the setup plan and its command), or "os dados já existem no ambiente <nome>".
4. **Roteiro:** one numbered list per profile. Each step has the action and the expected result.
5. **Resultado da validação do agente:** the tables of the report, with the date.
