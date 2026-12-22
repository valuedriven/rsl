# vigencia-das-execucoes Specification

## Purpose
Garantir que a defasagem da cadeia nunca interrompa o processamento: alteração no controle
terminológico ou nas STRs torna obsoletas, por cálculo, as etapas posteriores, e todo comando
que consome execuções prossegue com as últimas informações disponíveis e registra no relato as
defasagens — STR fora do quadro, procedimento fora da geração, execução fora do texto vigente.
A defasagem pode disparar regeneração automática ou manual (parametrizada), mecanismo de
change seguinte.

## Requirements

### Requirement: Exportação ausente é defasagem, nunca DADOS
A exportação que um comando lê e que não está no cache SHALL ser obtida do Zotero antes da
leitura, pelo ponto único de `acesso-ao-zotero`; obtida, MUST NOT figurar como defasagem. Só a
exportação que o comando precisava ler e não obteve — o Zotero não respondeu, ou o comando
roda com `--copia` — é defasagem: MUST NOT sair DADOS nem FONTE_EXTERNA por isso, e o comando
SHALL prosseguir com o que houver, nomeando o comando que a obtém com a base, a expressão e a
execução. Comando que não lê a exportação MUST NOT relatá-la como ausente.

#### Scenario: Exportação ausente na derivação
- **WHEN** a execução da geral da WoS não tem exportação no cache local e o Zotero responde
- **THEN** `corpus derivar` baixa a exportação, com o marcador, deriva sobre ela, não registra
  defasagem da obtenção e sai com OK

#### Scenario: Exportação ausente na recuperação
- **WHEN** as execuções da geral da base não têm exportação no cache local e o Zotero responde
- **THEN** `indicadores medir --recuperacao` baixa as exportações antes de ler, mede sobre
  elas e não relata exportação ausente

#### Scenario: Exportação ausente sem resposta do Zotero
- **WHEN** duas execuções lidas não têm exportação no cache e o Zotero não responde ao pedido
  da primeira
- **THEN** o comando não faz pedido para a segunda, prossegue com o que há, registra as duas
  exportações como defasagem, cada uma com `buscas obter` com a sua base, expressão e
  execução, e não sai com DADOS nem FONTE_EXTERNA por isso

#### Scenario: Exportação ausente em comando que não a lê
- **WHEN** a execução da geral da WoS não tem exportação no cache e se executa `corpus contar`
  ou `corpus deduplicar`
- **THEN** o comando não acessa o Zotero por ela e não registra defasagem de exportação
  ausente

### Requirement: Elos da cadeia
A cadeia SHALL ser considerada defasada quando qualquer um destes elos está defasado:
- uma STR do protocolo não é a gerada do quadro da sua faceta;
- o procedimento gravado de uma base lida não é o gerado da sua fonte;
- uma execução lida tem texto registrado diferente do texto vigente da expressão na fonte da
  base, ou não tem texto registrado.

#### Scenario: Quadro editado, STRs ainda não regeneradas
- **WHEN** o pesquisador acrescenta um termo ao quadro da faceta das práticas do processo de
  ensino-aprendizagem e não regenera as STRs
- **THEN** todo comando da lista prossegue e registra a STR dessa faceta defasada com
  `termos validar --gravar`, mesmo que o texto das execuções seja igual ao da STR antiga

#### Scenario: STRs regeneradas, buscas não reexecutadas
- **WHEN** as STRs e os procedimentos foram regenerados depois da mudança do quadro e as
  execuções não foram refeitas
- **THEN** todo comando da lista prossegue e registra as execuções com o motivo "texto
  diferente do vigente" e a reexecução com importação

#### Scenario: Mudança do quadro que não altera a STR
- **WHEN** a mudança do quadro não altera a STR gerada (termo subsumido)
- **THEN** nenhuma execução fica defasada; só o procedimento das bases fica defasado, pelo
  selo do quadro, e os comandos registram só esse elo

### Requirement: Registro por base e na união
A defasagem SHALL ser registrada por base. O comando que processa base por base SHALL
processar todas as bases com as últimas informações disponíveis e registrar a defasagem da sua
base em cada uma. O comando que calcula sobre a união SHALL registrar a defasagem de cada base
defasada e prosseguir. Nenhuma defasagem bloqueia base ou comando.

#### Scenario: Uma base defasada entre várias na medida por base
- **WHEN** só a Scopus tem execução defasada e se executa `indicadores medir --sensibilidade`
  sem base
- **THEN** a WoS é medida e a Scopus é processada com o que há, registrando a defasagem, e o
  código é OK

#### Scenario: Uma base defasada na união
- **WHEN** só a Scopus tem execução defasada e se executa `corpus derivar`
- **THEN** o comando deriva sobre a união, registra a defasagem da Scopus no relato e sai com
  OK

### Requirement: Diagnóstico e manutenção relatam sem recusar
`projeto mostrar` e `projeto avaliar` SHALL relatar a cadeia defasada como estado, sem recusar.
Os comandos de manutenção do registro (`buscas importar`, `buscas versionar`,
`buscas expurgar`, `buscas obter`) MUST NOT ser bloqueados pela execução defasada, porque são
eles que a corrigem.

#### Scenario: Reexecução depois da mudança
- **WHEN** as execuções da Scopus estão defasadas e as STRs e o procedimento estão vigentes
- **THEN** `buscas importar` da nova execução da Scopus segue

### Requirement: Autoteste prova o relato, não a interrupção
O autoteste SHALL provar, para cada comando da lista, que a defasagem por cada elo não o
interrompe e fica registrada no relato, com o elo, a base e o motivo, e que o código é OK.
SHALL provar também que a mudança do quadro que não altera a STR deixa defasado só o
procedimento, pelo selo do quadro, sem execução defasada. Cada
caso MUST falhar quando o relato da defasagem é retirado da leitura das execuções.

#### Scenario: Relato retirado
- **WHEN** o autoteste desliga o relato da defasagem na leitura das execuções
- **THEN** os casos de relato falham, nomeando o comando

### Requirement: Defasagem registrada sem interrupção
Os comandos `indicadores medir`, `indicadores diagnosticar`, `indicadores simular`,
`indicadores gerar`, `corpus deduplicar`, `corpus complementar`, `corpus derivar`,
`corpus filtrar` e `corpus contar` SHALL ler as execuções pela `Leitura` do registro, do cache
local, antes de qualquer gravação. O único acesso externo admitido antes da leitura é o da
leitura das exportações que o comando lê, pela exigência "Análises leem a cópia conferida com o
Zotero" de `acesso-ao-zotero`. Cadeia defasada MUST NOT interrompê-los: o comando SHALL
prosseguir, registrar no relato cada elo defasado — elo, base e comando que o corrige — e sair
com OK.

#### Scenario: Execução defasada na anatomia
- **WHEN** a execução de um nível da anatomia da Scopus tem texto diferente do vigente
- **THEN** `indicadores diagnosticar --recuperacao --base scopus` não pula nem recusa o nível,
  processa com o que há, registra a execução e o motivo no relato, e sai com OK

#### Scenario: Corpus sobre a geral defasada
- **WHEN** a geral da WoS está registrada com o texto de antes da mudança das STRs
- **THEN** `corpus derivar` deriva sobre a execução disponível, registra no relato a defasagem
  da WoS (a geral e a execução), grava as saídas e sai com OK

#### Scenario: Deduplicação não toca o Zotero
- **WHEN** a cadeia está defasada e se executa `corpus deduplicar --gravar`
- **THEN** o comando lê o cache local, registra as defasagens e prossegue — com `--gravar` ou
  no ensaio sem `--gravar` — sem acessar o Zotero nem exigir baixa
