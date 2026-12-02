use @AGENTS.md

# Claude Code neste projeto

Particularidades do Claude Code. O contrato geral está no `AGENTS.md`; o que vale para o
projeto, no `README.md`.

## Quando abrir change do OpenSpec

- **Abre change** só a mudança de comportamento dos scripts: requisito novo, alterado ou
  retirado de uma spec.
- **Edita direto**, seguido de `projeto autoteste`, o que não muda comportamento: renomear,
  mover caminho, corrigir redação, documentação, skill, configuração do agente. O commit
  isolado é o registro.
- Agrupar mudanças pequenas numa change só; `openspec-verify-change` apenas em change com
  delta de spec.
- Durante o apply, ler o `tasks.md` da change; não rodar `openspec status` para acompanhar.

## Sessões

- Uma sessão por fase: `/clear` depois de aprovar a proposta, antes do apply, e depois de
  arquivar. O custo de cada chamada cresce com o contexto acumulado.
- Saída longa de comando (autoteste, diff, exportação) vai filtrada: `grep`, `tail`, contagem.
  Não repetir no contexto o que já foi lido.

## Seleção de modelo

A sessão principal roda no modelo que o pesquisador escolheu (`/model`); o agente não o
troca. O agente seleciona o modelo pela demanda **delegando a subagente** (ferramenta
Agent, parâmetro `model`), e fica autorizado a fazê-lo nos casos abaixo sem pedir:

| Demanda | Onde executar |
| --- | --- |
| decisão ou recomendação metodológica, interpretação, desenho de change, revisão crítica | sessão principal |
| varredura ampla de arquivos ou specs que só precisa devolver a conclusão | subagente `Explore`, `model: haiku` |
| implementação de tarefas já especificadas em `tasks.md`, edição mecânica em lote | subagente `general-purpose`, `model: sonnet` |
| rodar o autoteste ou uma conferência e resumir as falhas | subagente, `model: haiku` |

O subagente recebe a tarefa delimitada e devolve só o resultado; o que ele afirma, a sessão
principal confere antes de relatar como verificado. Decisão científica nunca se delega.
