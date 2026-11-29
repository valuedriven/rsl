# Spec Delta — sondagens-por-base

## ADDED Requirements

### Requirement: Resultado de sondagem em arquivo próprio
O resultado registrado de sondagem SHALL ficar só em `[dados] sondagens`, por padrão
`data/sondagens.json`, com no máximo uma entrada por base e sondagem.

#### Scenario: Arquivo de sondagens ausente
- **WHEN** `data/sondagens.json` não existe e se executa `dados conferir` ou `procedimentos
  gerar`
- **THEN** nenhuma base reprova por isso, e o roteiro sai sem resultado registrado

#### Scenario: Resultado repetido da mesma sondagem
- **WHEN** `data/sondagens.json` tem, em BD2, duas entradas de SD1
- **THEN** `dados conferir` reprova a Scopus, nomeando a sondagem repetida

### Requirement: Conferência das sondagens isolada do registro das execuções
A conferência do arquivo de sondagens, das citações de sondagem e da evidência das sondagens
SHALL ler só o arquivo de sondagens, a fonte e a pasta de evidência. O resultado dela MUST
NOT mudar com a presença, a ausência ou a validade do registro das execuções
(`[dados] registro`), e o problema desse registro MUST NOT ser atribuído às sondagens. O
`id` de cada resultado SHALL ter a forma de resultado de sondagem que a gramática declara;
fora dela, reprova só aquela base.

#### Scenario: Registro das execuções ausente
- **WHEN** `data/execucoes.json` não existe e o arquivo de sondagens está em dia com as
  fontes
- **THEN** `dados conferir` não relata problema de sondagem; o único problema é a falta do
  registro das execuções

#### Scenario: Id fora da forma
- **WHEN** um resultado de BD1 no arquivo de sondagens tem `id = "EX9"`
- **THEN** `dados conferir` reprova a WoS, nomeando o resultado e a forma exigida

### Requirement: Evidência sem resultado vigente é relatada
`dados conferir` SHALL relatar, sem reprovar, o arquivo sob `[dados] evidencia/sondagens/`
que nenhum resultado vigente cita, para que a evidência da sondagem refeita seja expurgada.

#### Scenario: Evidência órfã
- **WHEN** `data/evidencia/sondagens/wos/antiga.md` não é citado por nenhum resultado
  vigente do arquivo de sondagens
- **THEN** `dados conferir` relata o arquivo, sem reprovar, e o código não muda por esse
  relato

## MODIFIED Requirements

### Requirement: Registro do resultado por comando
`python3 -m rsl sondagens registrar <sigla> <SDn>` SHALL gravar, de forma atômica, o
resultado de uma sondagem em `bases.BDn.sondagens[]` do arquivo de sondagens, criando o
arquivo, com a base registrada, quando não existe. O registro da mesma sondagem na mesma
base SHALL substituir a entrada anterior. Recebe `--retorno` uma vez por consulta declarada,
na ordem, `--leitura` (número da leitura observada), `--data-hora` ISO 8601 obrigatório,
`--evidencia` (um ou mais arquivos) e, opcionais, `--submetido <k> <texto>` e
`--observacao`.

#### Scenario: Registro criado pelo comando
- **WHEN** `data/sondagens.json` não existe e se registra uma sondagem da ERIC
- **THEN** o arquivo criado traz a entrada de BD3, e `dados conferir` não o reprova

#### Scenario: Ajuda do registro
- **WHEN** se executa `sondagens registrar -h`
- **THEN** a ajuda mostra os argumentos e diz que `--data-hora` é obrigatório porque o
  registro costuma ser posterior à sondagem

#### Scenario: Sondagem refeita substitui a anterior
- **WHEN** BD2 já tem `sd1-2026-11-25` e se registra a SD1 de novo em 2026-11-27
- **THEN** BD2 passa a ter uma única entrada de SD1, com o id `sd1-2026-11-27`, e a
  anterior não é conservada

#### Scenario: Refeita no mesmo dia
- **WHEN** se registra a SD1 de novo na mesma data da entrada vigente
- **THEN** a entrada é substituída e mantém o id `sd1-<data>`

### Requirement: Forma do resultado registrado
O resultado gravado SHALL ter `id` (`sd<n>-<data>`), `sondagem`, `data_hora`, `consultas`
(texto submetido e retorno de cada uma), `leitura` (o número da leitura observada),
`evidencia` (caminhos relativos) e `observacao`. O resultado e o estado da leitura SHALL ser
lidos da fonte no momento da conferência, e não copiados para o arquivo. O texto submetido
de uma consulta por referência SHALL ser o literal resolvido no momento do registro, salvo
`--submetido`. Ao terminar, o comando SHALL exibir a citação `BDn/<id>` e, por elemento da
sondagem, a `situacao` e a `citacao` a aplicar na fonte. O comando MUST NOT alterar a fonte.

#### Scenario: Sondagem já feita registrada depois
- **WHEN** se executa `sondagens registrar eric SD3 --retorno 0 --retorno 214 --leitura 2
  --data-hora 2026-11-12T15:40 --evidencia data/evidencia/sondagens/eric_sd3.png`
- **THEN** o arquivo ganha, em BD3, o resultado `sd3-2026-11-12`, com as duas consultas
  declaradas, os seus retornos e a leitura `2`. A saída mostra `BD3/sd3-2026-11-12` e os
  elementos de SD3 com a situação da leitura 2

#### Scenario: Registro de consulta por referência
- **WHEN** se registra a SD5 da WoS, cuja consulta declara `expressao = "EB4"`
- **THEN** o texto gravado da consulta é o literal de EB4 naquele momento, não a referência

#### Scenario: Leitura lida da fonte
- **WHEN** o resultado `sd3-2026-11-12` aponta a leitura 2 e a leitura 2 da fonte da ERIC
  passa a ter outro `estado`
- **THEN** a conferência e o roteiro usam o `estado` novo, sem alteração do arquivo de
  sondagens

### Requirement: Resultado registrado conferido
`dados conferir` MUST reprovar só aquela base quando um resultado de
`bases.BDn.sondagens` do arquivo de sondagens:
- não tem um campo obrigatório;
- repete o `id` na base;
- repete a `sondagem` na base;
- tem `sondagem` que não existe na fonte da base;
- tem `leitura` que não é inteiro, ou fora das leituras declaradas.

`dados conferir` MUST também reprovar só aquela base o resultado não incorporado: aquele
cuja leitura leva a uma situação diferente da que o elemento tem na fonte, ou, na leitura de
`medicao`, cuja `citacao` na fonte não é a do resultado. A reprovação SHALL nomear o
elemento e a mudança a aplicar na fonte.

#### Scenario: Resultado de sondagem inexistente
- **WHEN** o arquivo de sondagens tem, em BD3, um resultado com `sondagem = "SD9"`, e a
  fonte da ERIC não tem SD9
- **THEN** `dados conferir` reprova a ERIC, nomeando o resultado e SD9

#### Scenario: Resultado ainda não levado à fonte
- **WHEN** `sd3-2026-11-12` registra a leitura de estado `medicao`, e o elemento de SD3
  ainda é `nao_verificado` na fonte da ERIC
- **THEN** `dados conferir` reprova a ERIC, nomeando o elemento e a citação
  `BD3/sd3-2026-11-12` a aplicar

#### Scenario: Citação de outro resultado
- **WHEN** o elemento da WoS cita `BD1/sd1-2026-11-25`, e o resultado vigente de SD1 é
  `sd1-2026-11-27`
- **THEN** `dados conferir` reprova a WoS, nomeando o elemento e a citação vigente

#### Scenario: Resultado admitido
- **WHEN** o resultado registra a leitura que a fonte já aplica ao elemento, com a citação
  dela
- **THEN** essa dimensão não reprova

### Requirement: Forma de cada sondagem no roteiro
Cada sondagem SHALL vir em `#### SDn — <objetivo>`, nesta ordem:
1. os elementos verificados, com a situação atual;
2. os pré-requisitos;
3. cada consulta em bloco cercado que contém só a consulta, pronta para colar, precedida do
   papel e do lugar de submissão; na consulta por referência, também da origem (expressão,
   consulta e transformação) e do número de caracteres;
4. os passos numerados;
5. o que observar;
6. a tabela de leitura, com resultado, conclusão e estado;
7. a evidência a registrar;
8. o resultado registrado vigente, com a citação `(BDn/<id>)`, a data e a leitura, quando
   houver.

#### Scenario: Sondagem de proximidade
- **WHEN** a fonte da WoS declara a SD1, com o teste `TS=(ontology NEAR/5 education)`, o
  controle `TS=(ontology AND education)` e três leituras
- **THEN** o procedimento da WoS traz `#### SD1 — …` com os dois blocos rotulados "teste"
  e "controle", a tabela com as três leituras e a linha "NEAR/x entre grupos" com SD1 na
  coluna "Sondagem"

#### Scenario: Consulta por referência no roteiro
- **WHEN** a SD5 da WoS declara `expressao = "EB4"`
- **THEN** a linha que precede o bloco diz que a consulta é EB4 e o seu número de
  caracteres, e o bloco contém só o texto de EB4

#### Scenario: Strings alteradas
- **WHEN** o quadro terminológico muda, as strings e o procedimento da WoS são regenerados
- **THEN** o bloco da SD5 acompanha o novo texto de EB4 sem edição da fonte, e o
  procedimento não gerado de novo reprova em `documentos conferir`

#### Scenario: Resultado registrado no roteiro
- **WHEN** a SD1 da Scopus tem `sd1-2026-11-27` e a SD3 continua sem resultado
- **THEN** o roteiro da Scopus traz, na SD1, uma linha com `(BD2/sd1-2026-11-27)`, a data e
  a leitura, e não traz resultado na SD3

### Requirement: Autoteste prova o roteiro e o registro
O autoteste SHALL provar, numa cópia, cada validação, recusa e conferência desta
capacidade, e cada caso MUST falhar com a validação ou a recusa correspondente desligada.

#### Scenario: Casos cobertos
- **WHEN** se executa `projeto autoteste`
- **THEN** há caso para elemento não verificado sem sondagem, leitura inconclusiva ausente,
  ciclo em `depende_de`, ordem do roteiro, gravação de `sondagens registrar`, recusa sem
  evidência e com número de retornos errado, arquivo criado com a base registrada,
  substituição da sondagem refeita, e, em `dados conferir`, resultado com sondagem
  inexistente, com `id` repetido ou fora da forma, com a mesma sondagem repetida, com
  leitura não inteira ou não declarada, resultado ainda não levado à fonte, evidência órfã,
  e citação de sondagem válida, inexistente, de outra base e existente só no registro das
  execuções. Os casos de sondagem rodam sem o registro das execuções. Há caso também para consulta por referência igual ao
  bloco da seção 4, `mais_longa`, `sem_proximidade`, `metade`, cada referência inválida,
  consulta em prosa, consulta por referência que acompanha as strings alteradas, e texto
  resolvido no registro

#### Scenario: Exigência de evidência desligada
- **WHEN** a recusa por falta de evidência é desligada
- **THEN** o caso do registro sem evidência falha

#### Scenario: Conferência de consulta literal desligada
- **WHEN** a recusa de marca de referência em `texto` é desligada
- **THEN** o caso da consulta em prosa falha

#### Scenario: Reprovação do resultado não incorporado desligada
- **WHEN** a reprovação do resultado não levado à fonte é desligada
- **THEN** o caso do resultado ainda não levado à fonte falha
