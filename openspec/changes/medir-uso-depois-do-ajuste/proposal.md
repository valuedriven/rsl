# Proposal

## Why

A change `reduzir-contexto-e-latencia` deixou como única pendência a comparação de custo e
latência depois de uma semana de uso do perfil `equilibrio`. Essa comparação não cabe no mesmo
change: ela só existe uma semana depois, e o script da linha de base não mede o período
posterior — ele filtra **sessões** pelo instante de corte, não mensagens, de modo que uma
sessão aberta antes do corte e usada depois entra inteira na linha de base, e o período novo
não é isolável. Sem corrigir isso, o critério de aceite (queda de 20% em passos por mensagem e
tokens por passo, 25% no p90) não é verificável.

## What Changes

- Corrigir `medicao.py`: filtrar mensagens e partes pelo instante de corte, além da sessão, e
  medir cada período em separado (`--antes`, `--depois`; sem opção, os dois).
- Recalcular a linha de base com o script corrigido e substituir a tabela de `medicao.md`.
- Depois de uma semana de uso do perfil, medir o período novo e comparar com a linha de base.
- Registrar a composição do período, a decisão de aceite ou de ajuste do perfil e o resultado
  no relato desta change.

**Fora de escopo:** mudar `opencode.jsonc`, `AGENTS.md`, as skills, o protocolo ou o
comportamento dos scripts; a configuração é objeto da change `reduzir-contexto-e-latencia`.

## Capabilities

### New Capabilities

- Nenhuma.

### Modified Capabilities

- Nenhuma; a mudança é de ferramenta de medição e relato. O `.openspec.yaml` declara
  `skip_specs: true`.

## Impact

`medicao.py` e `medicao.md`, movidos de `reduzir-contexto-e-latencia`, e a linha de base
registrada. Sem alteração em `src/rsl/`, no protocolo ou na configuração.
