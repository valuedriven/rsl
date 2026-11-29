## ADDED Requirements

### Requirement: Exportação de sondagem identificada por hash
A exportação usada numa sondagem SHALL ficar em `[dados] temporarios`, fora do controle de
versão. O resultado registrado SHALL guardar, em `exportacao`, o nome do arquivo, o SHA-256 e
as contagens calculadas pelo comando: registros, com título, com resumo, com palavras-chave e
com DOI. `dados conferir` MUST reprovar a base quando o arquivo existe e o SHA-256 difere; a
ausência do arquivo não reprova.

#### Scenario: Exportação registrada
- **WHEN** se registra a SD8 da WoS com `--exportacao tmp/sondagens/wos/SD8_2026-11-25T1912.ris`
- **THEN** o resultado traz o nome do arquivo, o SHA-256 e as contagens calculadas dele, e o
  arquivo não entra no controle de versão

#### Scenario: Arquivo ausente num clone
- **WHEN** o resultado de SD8 traz `exportacao` e o arquivo não existe em `tmp/`
- **THEN** `dados conferir` não reprova por isso

#### Scenario: Arquivo alterado
- **WHEN** o arquivo nomeado em `exportacao` existe e o SHA-256 dele difere do registrado
- **THEN** `dados conferir` reprova a WoS, nomeando o resultado e o arquivo

## MODIFIED Requirements

### Requirement: Sondagem declarada como roteiro executável
Cada `[[sondagens]]` da fonte da base SHALL ter os campos que a gramática declara: `id`
(`SDn`, em sequência por base), `elementos` (elementos de `[[sintaxe]]` ou regras de
`[[regras_de_montagem]]` da mesma fonte), `objetivo`, `pre_requisitos`, `consultas`,
`passos`, `observar` e `leituras`; `depende_de` é opcional. O campo ausente, o campo
retirado `evidencia`, ou o elemento que não existe, MUST reprovar a base com
PROTOCOLO_ILEGIVEL, nomeando a sondagem e o campo.

#### Scenario: Elemento inexistente
- **WHEN** a SD2 da WoS aponta o elemento "Proximidade entre frases", que não está em
  `[[sintaxe]]`
- **THEN** a leitura da WoS reprova, nomeando SD2 e o elemento

#### Scenario: Campo de evidência no roteiro
- **WHEN** a SD1 da WoS ainda declara `evidencia = ["captura da tela de cada consulta"]`
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando SD1 e o campo retirado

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
7. o resultado registrado vigente, com a citação `(BDn/<id>)`, a data e a leitura, quando
   houver.

O roteiro MUST NOT pedir evidência a guardar em arquivo: o que se registra é o resultado, por
`sondagens registrar`.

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

#### Scenario: Sem evidência a registrar
- **WHEN** o procedimento de qualquer base é gerado
- **THEN** nenhuma sondagem traz o bloco "Evidência a registrar"

### Requirement: Registro do resultado por comando
`python3 -m rsl sondagens registrar <sigla> <SDn>` SHALL gravar, de forma atômica, o
resultado de uma sondagem em `bases.BDn.sondagens[]` do arquivo de sondagens, criando o
arquivo, com a base registrada, quando não existe. O registro da mesma sondagem na mesma
base SHALL substituir a entrada anterior. Recebe `--retorno` uma vez por consulta declarada,
na ordem, `--leitura` (número da leitura observada), `--data-hora` ISO 8601 obrigatório e,
opcionais, `--submetido <k> <texto>`, `--mensagem <k> <texto>` (mensagem exibida pela
interface na consulta k), `--exportacao <arquivo>` e `--observacao`. O resultado registrado é
a evidência da sondagem: nenhum arquivo de transcrição o acompanha.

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
- **THEN** a entrada é substituída e mantém o id da entrada vigente: `sd1-<data>`, ou o id
  migrado com sufixo, quando é esse o vigente (`sd1-2026-11-25-2`), porque a fonte o cita

#### Scenario: Registro sem arquivo de evidência
- **WHEN** se executa `sondagens registrar eric SD3 --retorno 0 --retorno 214 --leitura 2
  --data-hora 2026-11-12T15:40`
- **THEN** o resultado é gravado, e nenhum arquivo se cria sob `data/` além do arquivo de
  sondagens

#### Scenario: Mensagem da interface
- **WHEN** se registra a SD8 da ERIC com `--mensagem 2 "No results matched your query."`
- **THEN** a segunda consulta do resultado traz essa mensagem, ao lado do texto e do retorno

### Requirement: Forma do resultado registrado
O resultado gravado SHALL ter `id` (`sd<n>-<data>`), `sondagem`, `data_hora`, `consultas`
(texto submetido, retorno e, quando houver, mensagem da interface de cada uma), `leitura` (o
número da leitura observada) e `observacao`, e, quando houver exportação, `exportacao`. O
resultado e o estado da leitura SHALL ser lidos da fonte no momento da conferência, e não
copiados para o arquivo. O texto submetido de uma consulta por referência SHALL ser o
literal resolvido no momento do registro, salvo `--submetido`. Ao terminar, o comando SHALL
exibir a citação `BDn/<id>` e, por elemento da sondagem, a `situacao` e a `citacao` a
aplicar na fonte. O comando MUST NOT alterar a fonte.

#### Scenario: Sondagem já feita registrada depois
- **WHEN** se executa `sondagens registrar eric SD3 --retorno 0 --retorno 214 --leitura 2
  --data-hora 2026-11-12T15:40`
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

### Requirement: Registro recusado sem lastro
`sondagens registrar` MUST recusar a gravação, sem gravar, quando:
- a sigla não é base do protocolo, com o código USO;
- a fonte não declara a sondagem, com PROTOCOLO_ILEGIVEL;
- o número de `--retorno` difere do número de consultas declaradas, com USO;
- a leitura não existe, com USO;
- falta `--data-hora`, com USO;
- `--mensagem` ou `--submetido` nomeia consulta que não existe, com USO;
- o arquivo de `--exportacao` não existe, com DADOS;
- o arquivo de `--exportacao` fica fora de `[dados] temporarios`, com USO;
- se passa a opção retirada `--evidencia`, com USO.

#### Scenario: Sem evidência
- **WHEN** se executa `sondagens registrar eric SD3 --retorno 0 --retorno 214 --leitura 2
  --data-hora 2026-11-12T15:40 --evidencia data/evidencia/sondagens/eric_sd3.md`
- **THEN** nada é gravado, e a saída tem o código USO e diz que o resultado registrado é a
  evidência da sondagem e que a exportação, se houver, vai em `--exportacao`

#### Scenario: Exportação em data/
- **WHEN** se executa `sondagens registrar wos SD8 ... --exportacao data/SD8.ris`
- **THEN** nada é gravado, e a saída tem o código USO e diz que a exportação fica em
  `[dados] temporarios`

#### Scenario: Mensagem de consulta inexistente
- **WHEN** a SD3 da ERIC declara duas consultas e se passa `--mensagem 3 "..."`
- **THEN** nada é gravado, e a saída tem o código USO, nomeando a consulta 3

### Requirement: Resultado registrado conferido
`dados conferir` MUST reprovar só aquela base quando um resultado de
`bases.BDn.sondagens` do arquivo de sondagens:
- não tem um campo obrigatório;
- traz o campo retirado `evidencia`;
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

#### Scenario: Campo de evidência retirado
- **WHEN** um resultado de BD1 traz `evidencia`
- **THEN** `dados conferir` reprova a WoS, nomeando o resultado e o campo retirado

### Requirement: Autoteste prova o roteiro e o registro
O autoteste SHALL provar, numa cópia, cada validação, recusa e conferência desta
capacidade, e cada caso MUST falhar com a validação ou a recusa correspondente desligada.

#### Scenario: Casos cobertos
- **WHEN** se executa `projeto autoteste`
- **THEN** há caso para elemento não verificado sem sondagem, leitura inconclusiva ausente,
  ciclo em `depende_de`, ordem do roteiro, gravação de `sondagens registrar`, registro sem
  arquivo de evidência, mensagem da interface, recusa com `--evidencia`, com número de retornos errado, com
  mensagem de consulta inexistente e com exportação fora dos temporários, hash e contagens
  calculados da exportação, arquivo criado com a base registrada, substituição da sondagem
  refeita, e, em `dados conferir`, resultado com sondagem inexistente, com `id` repetido ou
  fora da forma, com a mesma sondagem repetida, com leitura não inteira ou não declarada, com
  o campo `evidencia`, com exportação de SHA-256 divergente, resultado ainda não levado à
  fonte, e citação de sondagem válida, inexistente, de outra base e existente só no registro
  das execuções. Os casos de sondagem rodam sem o registro das execuções. Há caso também para
  consulta por referência igual ao bloco da seção 4, `mais_longa`, `sem_proximidade`,
  `metade`, cada referência inválida, consulta em prosa, consulta por referência que
  acompanha as strings alteradas, e texto resolvido no registro

#### Scenario: Exigência de evidência desligada
- **WHEN** a recusa da opção retirada `--evidencia` é desligada
- **THEN** o caso do registro com `--evidencia` falha

#### Scenario: Recusa da exportação fora dos temporários desligada
- **WHEN** a recusa de `--exportacao` fora de `[dados] temporarios` é desligada
- **THEN** o caso da exportação em `data/` falha

#### Scenario: Conferência do hash desligada
- **WHEN** a reprovação do SHA-256 divergente é desligada
- **THEN** o caso da exportação alterada falha

#### Scenario: Conferência de consulta literal desligada
- **WHEN** a recusa de marca de referência em `texto` é desligada
- **THEN** o caso da consulta em prosa falha

#### Scenario: Reprovação do resultado não incorporado desligada
- **WHEN** a reprovação do resultado não levado à fonte é desligada
- **THEN** o caso do resultado ainda não levado à fonte falha

### Requirement: Conferência das sondagens isolada do registro das execuções
A conferência do arquivo de sondagens, das citações de sondagem e da exportação das
sondagens SHALL ler só o arquivo de sondagens, a fonte e a exportação em
`[dados] temporarios`. O resultado dela MUST NOT mudar com a presença, a ausência ou a
validade do registro das execuções (`[dados] registro`), e o problema desse registro MUST NOT
ser atribuído às sondagens. O `id` de cada resultado SHALL ter a forma de resultado de
sondagem que a gramática declara; fora dela, reprova só aquela base.

#### Scenario: Registro das execuções ausente
- **WHEN** `data/execucoes.json` não existe e o arquivo de sondagens está em dia com as
  fontes
- **THEN** `dados conferir` não relata problema de sondagem; o único problema é a falta do
  registro das execuções

#### Scenario: Id fora da forma
- **WHEN** um resultado de BD1 no arquivo de sondagens tem `id = "EX9"`
- **THEN** `dados conferir` reprova a WoS, nomeando o resultado e a forma exigida

## REMOVED Requirements

### Requirement: Evidência sem resultado vigente é relatada
**Reason**: não há mais arquivo de evidência de sondagem versionado. A transcrição deixa de
existir, e a exportação fica em `tmp/`, identificada por hash no resultado; a órfã deixa de
ser possível em `data/`, e a pasta fechada ("Pasta dos registros fechada", em
`interface-de-comando`) reprova qualquer arquivo que volte a aparecer ali.
**Migration**: a migração confere cada transcrição contra o resultado registrado, leva a
mensagem da interface ao campo da consulta, move os dois `.ris` para `tmp/` com hash e
contagens, e remove `data/evidencia/sondagens/`.
