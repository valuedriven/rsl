# OpenCode neste projeto

Particularidades do OpenCode. O contrato geral está no `AGENTS.md`; o estado do projeto, no
`README.md`. Este arquivo é carregado por `instructions` no `opencode.jsonc`, porque o
OpenCode lê o `AGENTS.md` sozinho e não lê o `CLAUDE.md` quando aquele existe.

## Perfis de configuração

O `opencode.jsonc` traz o perfil ativo `equilibrio` e, no cabeçalho, os valores de `rapido`
e `economico`. Trocar de perfil é editar os quatro valores marcados com `perfil:` e rodar
`opencode reload`. O modelo não muda entre perfis; o `rapido` só baixa o esforço de
raciocínio se o modelo aceitar variante — conferir em `/models` antes de usar `#low`.

## Quando abrir change do OpenSpec

- **Abre change** só a mudança de comportamento dos scripts: requisito novo, alterado ou
  retirado de uma spec.
- **Edita direto**, seguido de `projeto autoteste`, o que não muda comportamento: renomear,
  mover caminho, corrigir redação, documentação, skill, configuração do agente. O commit
  isolado é o registro.
- Agrupar mudanças pequenas numa change só; verificação formal apenas em change com delta de
  spec.
- Durante o apply, ler o `tasks.md` da change e marcar as caixas; não rodar `openspec status`
  para acompanhar.

## Sessões e handoff

Uma sessão por etapa: proposta, apply, verificação, arquivamento, execução da busca. O
handoff é um bloco de no máximo 15 linhas, montado a partir de `projeto panorama`:

```text
ETAPA: M3/E2 — Localização dos estudos
ÚLTIMA EXECUÇÃO: <comando> em <data> — <resultado em uma linha>
PENDÊNCIAS ABERTAS: PD31, PD40 — <quantas>, detalhe em `projeto panorama`
PRÓXIMO PASSO: <um comando, sem explicação repetida>
```

Não repetir no handoff o que o `README.md` já registra; citar o caminho.

## Modelo e subagentes

A sessão principal roda no modelo do `opencode.jsonc`; o agente não o troca. A escolha por
demanda é feita **delegando**:

| Demanda | Onde executar |
| --- | --- |
| decisão ou recomendação metodológica, interpretação, desenho de change, revisão crítica | sessão principal |
| varredura ampla de arquivos ou specs que só precisa devolver a conclusão | subagente `explore` |
| implementação de tarefas já especificadas em `tasks.md`, edição mecânica em lote | subagente `general` |

O subagente recebe a tarefa delimitada e devolve só o resultado; o que ele afirma, a sessão
principal confere antes de relatar como verificado. Decisão científica nunca se delega.
