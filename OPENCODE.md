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
- **Edita direto**, seguido de `projeto validar --autoteste`, o que não muda comportamento: renomear,
  mover caminho, corrigir redação, documentação, skill, configuração do agente. O commit
  isolado é o registro.
- Agrupar mudanças pequenas numa change só; verificação formal apenas em change com delta de
  spec.
- Durante o apply, ler o `tasks.md` da change e marcar as caixas; não rodar `openspec status`
  para acompanhar.

## Git das changes

Aplica o princípio "Cada mudança na sua linha de trabalho" do `AGENTS.md` (§3). Vale para
qualquer agente, também para o Claude Code.

- **Branch e worktree por change.** A proposta nasce no `main`, e o pesquisador a commita. No
  início do apply, o agente cria a branch com o nome da change e um worktree ao lado do
  repositório (`../rsl-<nome curto>`), a partir do `main`; se a branch já existe, primeiro
  `git merge main` nela. Daí em diante, execução e verificação acontecem nesse worktree, na
  branch da change: o código e os artefatos (`tasks.md`, `design.md`, deltas) se editam e se
  commitam ali; a verificação não troca de branch nem implementa tarefas.
- **Commit autorizado, sem pedido, só na branch da change**, ao fim de cada bloco de tarefas,
  com o autoteste do bloco aprovado. Mensagem em português; o corpo declara ferramenta, modelo
  e finalidade (README, "Uso de IA").
- **Nunca sem pedido:** commit direto no `main` (fora o merge do arquivamento), push, rebase,
  reescrita de histórico, `--force`, `--no-verify`.
- **Arquivar inclui o merge no `main`.** Na branch: `git merge main`, autoteste aprovado,
  sincronização das specs e `openspec archive`, com commit. Depois, no `main`:
  `git merge --no-ff <branch>`. Sem esse merge, a change não está arquivada. Se houver
  conflito, ou alteração não commitada no `main` em arquivo que o merge toca, parar e relatar.
- **Branch excluída logo após o arquivamento.** No mesmo passo, sem pedido: `git worktree
  remove ../rsl-<nome curto>` e `git branch -d <branch>`. O `-d` recusa branch não incorporada:
  a recusa indica que o merge não entrou, e aí se para e relata, sem trocar por `-D`. O
  arquivamento só termina com a branch e o worktree removidos.

## Execução autônoma das changes

Acionada quando o pesquisador pede para executar as changes (no Claude Code,
`/executar-changes`), com nomes ou sem eles. Sem nomes, valem as pastas de
`openspec/changes/` com prefixo numérico, em ordem crescente. A sessão que recebe o pedido
é o **orquestrador**: não lê nem edita código; lê os títulos do `tasks.md`, os relatórios dos
subagentes e saídas filtradas. O contexto de cada bloco nasce e morre num subagente novo, e
é isso que substitui a sessão por etapa.

**Antes de começar**, para cada change: pasta commitada no `main`, `openspec validate <change>`
aprovado e `main` sem alteração pendente. Falhou alguma: não começa e relata.

**Por change**, em sequência:

1. **Preparar.** Branch e worktree conforme "Git das changes"; o bloco de preparação do
   `tasks.md` é do orquestrador, que o marca e commita.
2. **Blocos.** Para cada `## N.` com caixa aberta, delegar ao subagente `executor-de-bloco`
   (change, caminho absoluto do worktree, número do bloco). Com o relatório CONCLUÍDO, o
   orquestrador confere (`git -C <worktree> status --short`, caixas marcadas), roda o
   autoteste completo uma vez e, aprovado, marca a tarefa de commit do bloco e commita na
   branch. Autoteste reprovado: um executor novo recebe o bloco com a falha; na segunda
   reprovação, parar.
3. **Verificar**, só em change com delta de spec: subagente `verificador-de-change`. Achado
   MECÂNICO vira bloco de correção para um executor novo, com nova verificação depois; uma
   rodada só. Achado DECISÃO para.
4. **Arquivar** conforme "Git das changes", com o merge no `main` e a exclusão da branch e
   do worktree. Só então a próxima change começa, a partir do `main` atualizado.

**Parar e relatar**, sem passar à change seguinte: BLOQUEIO de executor, achado DECISÃO,
segunda reprovação do mesmo bloco, conflito de merge, `main` sujo, recusa do `branch -d`, ou
tarefa que exija `--gravar` no projeto real, escrita no Zotero ou consulta a fonte externa.
A parada preserva a branch e o worktree no estado em que estão, e o relato diz change,
bloco, motivo e as alternativas para o pesquisador decidir.

**Relato final**, uma linha por change: arquivada, ou onde parou e por quê.

O modelo de cada fase está na definição do subagente: no Claude Code, `model:` do arquivo em
`.claude/agents/`; no OpenCode, `model` do agente no `opencode.jsonc`.

## Sessões e handoff

Uma sessão por etapa: proposta, apply, verificação, arquivamento, execução da busca. Na
execução autônoma, os subagentes fazem esse corte sozinhos, bloco a bloco. O
handoff é um bloco de no máximo 15 linhas, montado a partir de `projeto mostrar`:

```text
ETAPA: M3/E2 — Localização dos estudos
ÚLTIMA EXECUÇÃO: <comando> em <data> — <resultado em uma linha>
PENDÊNCIAS ABERTAS: <quantas>, detalhe em `projeto mostrar --pendencias`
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
| um bloco do `tasks.md` na execução autônoma das changes | subagente `executor-de-bloco` |
| verificação da change na execução autônoma | subagente `verificador-de-change`, que só relata |

O subagente recebe a tarefa delimitada e devolve só o resultado; o que ele afirma, a sessão
principal confere antes de relatar como verificado. Decisão científica nunca se delega.
