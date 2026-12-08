# Design

## Context

Ver `proposal.md`. Os nomes afetados atravessam o parser, a gramática (fonte única dos
literais de forma), os leitores do protocolo, do guia e do grafo, as saídas e o autoteste,
além de cerca de quinze specs principais que os citam em cenários. A recusa de nome antigo,
com USO e sem alias, já é requisito vigente, provado pelo autoteste com "recusa desligada".
Os blocos de resultados selados dos `sondagens.toml` não contêm nenhum dos nomes afetados.

## Goals / Non-Goals

**Goals:** cada nome novo declarado num único lugar, e todo nome antigo recusado com o
código do leitor que o encontra.

**Non-Goals:** mudar cálculo, conteúdo de saída além dos nomes, ou reescrever registros
(`data/historico.md`, `data/pendencias.json`, `data/consulta_bases.json`).

## Decisions

### D1. Delta só onde o nome é o contrato
As specs delta modificam os requisitos em que o nome é o próprio contrato: lista de
subcomandos, forma de identificador, título do quadro, cabeçalho da tabela de expressões,
rótulos do guia, ações da derivação e o indicador de volume. As demais menções nas specs
principais, em cenários e na prosa de requisitos não modificados, são renomeação sem efeito
sobre comportamento. Elas se reescrevem por edição direta, depois da sincronização das
deltas, como manda a convenção do projeto. *Alternativa*: modificar todos os requisitos que
citam os nomes, como fez `padronizar-comandos` (cerca de 4 mil linhas de delta), rejeitada
pelo volume e pelo risco de divergência entre cópia e principal.

### D2. `filtragem derivar`, não `filtragem ordenar`
A lista fechada de verbos não tem `ordenar`, e `derivar` já descreve a ação: calcula das
execuções, sem nova consulta. Evita verbo novo.

### D3. Nome do papel declarado uma vez
O papel da expressão formada só pelas âncoras passa a se chamar `controle` (chave, JSON,
identificadores) e "expressão de controle" (ajuda, mensagens, relatórios). Os dois
literais ficam na gramática, ao lado do papel `executada`, e as saídas os importam dela.
`padroes.sonda` continua na lista de chaves estruturais recusadas.

### D4. Recusa pelo leitor que encontra o nome antigo
Comando antigo: USO, pelo mecanismo existente. Forma antiga no protocolo (`### CTn`, título
"Controle terminológico" da seção dos quadros, coluna "Execução", parâmetro
`capacidade_triagem`): PROTOCOLO_ILEGIVEL, com mensagem que nomeia a forma nova. Rótulo
`Fonte`/`Fontes` no guia: DADOS, como todo rótulo fora da gramática. Componente `CT`/`CTn`
no grafo: reprovação de referência inexistente, como hoje. Chave `[saidas] ordem_triagem` ou
`capacidade_triagem` no `config.toml`: CONFIGURACAO, nomeando a chave nova.

### D5. Migração atômica dos documentos
Como o leitor recusa as formas antigas, o código e os documentos que ele lê (protocolo,
guia, `docs/avaliacao.toml`, `config.toml`) mudam no mesmo commit. Em seguida, as saídas
geradas (`procedimento.md` de cada base e o bloco do catálogo) se regeneram, e não se editam.

## Risks / Trade-offs

- [A prosa de autoria do pesquisador usa "sonda" e "triagem" em sentido próprio, como na
  "sonda de precisão" da EB1 e na "triagem" do relato PRISMA] → a substituição não é
  cega: "triagem" fica onde designa a fase do PRISMA, e cada troca no protocolo se relata.
- [`analise/sensibilidade_<base>.toml` traz no cabeçalho "amostra da sonda"] → o cabeçalho
  muda só na regravação por `sensibilidade medir`, que preserva a classificação.
- [Os registros e o histórico mantêm os nomes antigos] → é intencional: o registro não se
  reescreve, e a correspondência fica em `proposal.md`.

## Migration Plan

Um commit por bloco de tarefas, com `autoteste executar` aprovado em cada um. Para reverter,
volta-se o commit, porque não há dado migrado fora do controle de versão.
