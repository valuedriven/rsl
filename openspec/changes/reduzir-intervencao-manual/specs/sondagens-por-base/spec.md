## ADDED Requirements

### Requirement: Leitura declarada como relação entre retornos
Uma leitura de `[[sondagens.leituras]]` SHALL poder declarar `relacao`, uma conjunção de
comparações (`<`, `<=`, `=`, `!=`, `>=`, `>`) entre os retornos das consultas da sondagem,
citados por `R<k>` na ordem das consultas, e inteiros não negativos, e, opcional, `conferir`,
o texto da verificação qualitativa que o retorno não decide. A leitura inconclusiva MUST NOT
declarar `relacao`. `relacao` que cite consulta inexistente, use operador fora do conjunto ou
não se deixe ler, e `conferir` em leitura sem `relacao`, MUST reprovar a base com
PROTOCOLO_ILEGIVEL, nomeando a sondagem e a leitura. Leitura sem `relacao` continua válida e
é decidida pelo pesquisador.

#### Scenario: Relação válida
- **WHEN** a leitura 1 da SD1 da BRAPCI declara `relacao = "0 < R2 < R1 <= R3, 0 < R4 <= R3"`
  e `conferir = "os registros abertos trazem as duas palavras"`
- **THEN** a leitura da BRAPCI não reprova

#### Scenario: Consulta inexistente na relação
- **WHEN** a SD1 da BRAPCI tem quatro consultas e uma leitura declara `relacao = "R5 > 0"`
- **THEN** a leitura da BRAPCI reprova com PROTOCOLO_ILEGIVEL, nomeando SD1, a leitura e `R5`

#### Scenario: Relação na leitura inconclusiva
- **WHEN** a leitura inconclusiva da SD3 da ERIC declara `relacao`
- **THEN** a leitura da ERIC reprova com PROTOCOLO_ILEGIVEL, nomeando SD3 e a leitura

### Requirement: Leitura calculada no registro
Quando toda leitura não inconclusiva da sondagem declara `relacao`, `busca sondar` SHALL
calcular a leitura pelos retornos informados: a única leitura cuja relação se verifica ou,
nenhuma se verificando, a inconclusiva. Retorno com `--mensagem` na mesma consulta SHALL
levar à leitura inconclusiva. O comando MUST recusar a gravação, sem gravar:
- quando mais de uma relação se verifica, com REPROVADO, nomeando as leituras, porque o
  roteiro é ambíguo;
- quando a leitura calculada declara `conferir` e falta `--conferido`, com USO, exibindo o
  texto a conferir;
- quando `--leitura` difere da calculada, com REPROVADO, salvo se `--leitura` aponta a
  inconclusiva e há `--observacao`, que registra a conferência qualitativa que falhou.
Sondagem com alguma leitura não inconclusiva sem `relacao` SHALL continuar exigindo
`--leitura`. O resultado SHALL registrar em `leitura_origem` se a leitura foi `calculada` ou
`declarada`.

#### Scenario: Leitura calculada sem conferência
- **WHEN** a SD3 da ERIC tem relações nas leituras e se executa `busca sondar eric SD3
  --retorno 0 --retorno 214 --data-hora 2026-11-12T15:40`
- **THEN** o resultado é gravado com a leitura cuja relação se verifica e
  `leitura_origem = "calculada"`

#### Scenario: Conferência qualitativa exigida
- **WHEN** a leitura calculada da SD1 da BRAPCI declara `conferir` e falta `--conferido`
- **THEN** nada é gravado, e a saída tem o código USO e mostra o texto a conferir

#### Scenario: Conferência qualitativa que falhou
- **WHEN** os retornos verificam a leitura 1 da SD1 da BRAPCI, mas os registros abertos não
  trazem as duas palavras, e se passa `--leitura 2 --observacao "registros sem a segunda
  palavra"`, sendo a 2 a inconclusiva
- **THEN** o resultado é gravado com a leitura 2 e `leitura_origem = "declarada"`

#### Scenario: Leitura declarada contra o cálculo
- **WHEN** a relação da leitura 1 se verifica e se passa `--leitura 3`, que não é a
  inconclusiva
- **THEN** nada é gravado, e a saída tem o código REPROVADO, nomeando a leitura calculada e a
  declarada

#### Scenario: Roteiro ambíguo
- **WHEN** as relações das leituras 1 e 2 se verificam com os mesmos retornos
- **THEN** nada é gravado, e a saída tem o código REPROVADO, nomeando as duas leituras

### Requirement: Folha de sessão das sondagens
`busca sondar <sigla> --folha [<SDn> ...]` SHALL gravar, no arquivo de
`[saidas] folha_sondagens` da pasta de `[saidas]`, a folha de sessão da base: para cada
sondagem pedida ou, sem `SDn`, para cada sondagem sem resultado registrado, na ordem das
dependências da §7 do procedimento, o texto de cada consulta e os campos a preencher
(`retorno`, `mensagem`, `submetido`, `data_hora`, `leitura`, `conferido`, `exportacao`,
`observacao`), com o texto de `conferir` de cada leitura. O comando MUST NOT alterar a pasta
da base. Folha existente MUST NOT ser sobrescrita sem `--substituir`, com USO. A chave
`[saidas] folha_sondagens` ausente MUST terminar com CONFIGURACAO, nomeando-a.

#### Scenario: Folha das pendentes
- **WHEN** a BRAPCI não tem resultado registrado e se executa `busca sondar brapci --folha`
- **THEN** a folha traz todas as sondagens da BRAPCI na ordem da §7, e o `sondagens.toml` não
  muda

#### Scenario: Folha preenchida protegida
- **WHEN** a folha da BRAPCI existe e se executa `busca sondar brapci --folha`
- **THEN** nada é gravado, e a saída tem o código USO e nomeia `--substituir`

### Requirement: Registro em lote
`busca sondar <sigla> --lote <arquivo>` SHALL registrar cada sondagem preenchida da folha
pelas mesmas regras do registro individual, inclusive a leitura calculada. Sondagem sem
nenhum `retorno` preenchido SHALL ser ignorada e listada. Se alguma sondagem preenchida for
recusada, o comando MUST NOT gravar nenhuma, MUST listar todas as recusas e MUST terminar
com o código mais grave entre elas. Sem recusa, SHALL gravar todas numa só escrita atômica do
bloco de resultados e exibir, por sondagem, a citação e a situação calculada. `--lote` com
`SDn` ou com opção de registro individual MUST sair com USO.

#### Scenario: Lote aceito
- **WHEN** a folha da BRAPCI traz SD1 a SD4 preenchidas e SD5 a SD9 em branco
- **THEN** o bloco ganha os quatro resultados numa só gravação, e a saída lista SD5 a SD9 como
  ignoradas

#### Scenario: Lote com uma recusa
- **WHEN** a SD2 da folha tem menos retornos que consultas
- **THEN** nenhum resultado é gravado, e a saída lista a recusa da SD2 e termina com USO

## MODIFIED Requirements

### Requirement: Registro do resultado por comando
`python3 -m rsl busca sondar <sigla> <SDn>`, com `--retorno`, SHALL gravar, de forma atômica, o
resultado de uma sondagem no bloco de resultados do `sondagens.toml` da base, criando o bloco
quando não existe. O registro da mesma sondagem SHALL substituir o resultado anterior.
Recebe `--retorno` uma vez por consulta declarada, na ordem, `--leitura` (número da leitura
observada, dispensado quando a leitura é calculada, conforme “Leitura calculada no
registro”), `--data-hora` ISO 8601 obrigatório e, opcionais, `--conferido`, `--submetido <k>
<texto>`, `--mensagem <k> <texto>` (mensagem exibida pela interface na consulta k),
`--exportacao <arquivo>` e `--observacao`. O resultado registrado é a evidência da sondagem:
nenhum arquivo de transcrição o acompanha.

#### Scenario: Registro criado pelo comando
- **WHEN** o `sondagens.toml` da ERIC não tem bloco de resultados e se registra a SD1
- **THEN** o arquivo ganha o bloco com o resultado, e `dados conferir` não o reprova

#### Scenario: Ajuda do registro
- **WHEN** se executa `busca sondar -h`
- **THEN** a ajuda mostra os argumentos e diz que `--data-hora` é obrigatório porque o
  registro costuma ser posterior à sondagem, e que `--leitura` é dispensado quando a leitura é
  calculada

#### Scenario: Sondagem refeita substitui a anterior
- **WHEN** a Scopus já tem `sd1-2026-11-25` e se registra a SD1 de novo em 2026-11-27
- **THEN** o bloco da Scopus passa a ter um único resultado de SD1, com o id
  `sd1-2026-11-27`, e o anterior não é conservado

#### Scenario: Refeita no mesmo dia
- **WHEN** se registra a SD1 de novo na mesma data do resultado vigente
- **THEN** o resultado é substituído e mantém o id do vigente: `sd1-<data>`, ou o id com
  sufixo, quando é esse o vigente (`sd1-2026-11-25-2`), porque a prosa da fonte pode citá-lo

#### Scenario: Registro sem arquivo de evidência
- **WHEN** se executa `busca sondar eric SD3 --retorno 0 --retorno 214 --leitura 2
  --data-hora 2026-11-12T15:40`
- **THEN** o resultado é gravado no `sondagens.toml` da ERIC, e nenhum outro arquivo do
  projeto é criado ou alterado

#### Scenario: Mensagem da interface
- **WHEN** se registra a SD8 da ERIC com `--mensagem 2 "No results matched your query."`
- **THEN** a segunda consulta do resultado traz essa mensagem, ao lado do texto e do retorno

### Requirement: Roteiro e registro no mesmo comando
`busca sondar <sigla> <SDn>` SHALL imprimir o roteiro quando chamado sem `--retorno` e
registrar o resultado quando chamado com `--retorno`. Sem `--retorno`, as opções próprias do
registro (`--leitura`, `--data-hora`, `--conferido`, `--mensagem`, `--submetido`,
`--exportacao`, `--observacao`) MUST sair com USO, sem gravar, nomeando a opção. Sem `SDn`,
o comando SHALL exigir `--folha` ou `--lote`, com USO.

#### Scenario: Roteiro antes da sondagem
- **WHEN** se executa `busca sondar wos SD9`
- **THEN** a saída traz o roteiro da SD9 sem resultado, e nenhum arquivo muda

#### Scenario: Opção de registro sem retorno
- **WHEN** se executa `busca sondar wos SD9 --leitura 1 --data-hora 2026-12-02T10:00`
- **THEN** a saída tem o código USO, nomeando `--leitura` e `--data-hora`, e nada é gravado

#### Scenario: Sigla sem sondagem nem lote
- **WHEN** se executa `busca sondar wos`
- **THEN** a saída tem o código USO e nomeia `SDn`, `--folha` e `--lote`

### Requirement: Forma do resultado registrado
O resultado gravado SHALL ter `id` (`sd<n>-<data>`), `sondagem`, `data_hora`, `consultas`
(texto submetido, retorno e, quando houver, mensagem da interface de cada uma), `leitura` (o
número da leitura observada), `leitura_origem` (`calculada` ou `declarada`), `observacao` e
`selo`, e, quando houver exportação,
`exportacao`. Resultado gravado antes de `leitura_origem` existir MAY não o ter, porque
acrescentá-lo alteraria o conteúdo selado; o registro novo MUST gravá-lo. O resultado e o estado da leitura SHALL ser lidos do roteiro no momento do
cálculo, e não copiados para o resultado. O texto submetido de uma consulta por referência
SHALL ser o literal resolvido no momento do registro, salvo `--submetido`. Ao terminar, o
comando SHALL exibir a citação `BDn/<id>` e, por elemento da sondagem e por capacidade que
ele sustenta, a situação e o estado calculados. O comando MUST NOT alterar o roteiro, o
`adaptador.toml` nem o `estrategia.toml`.

#### Scenario: Sondagem já feita registrada depois
- **WHEN** se executa `busca sondar eric SD3 --retorno 0 --retorno 214 --leitura 2
  --data-hora 2026-11-12T15:40`
- **THEN** o bloco da ERIC ganha o resultado `sd3-2026-11-12`, com as duas consultas, os
  retornos, a leitura `2` e o selo. A saída mostra `BD3/sd3-2026-11-12` e os elementos de SD3
  com a situação da leitura 2

#### Scenario: Registro de consulta por referência
- **WHEN** se registra a SD5 da WoS, cuja consulta declara `expressao = "EB4"`
- **THEN** o texto gravado da consulta é o literal de EB4 naquele momento, não a referência

#### Scenario: Leitura lida da fonte
- **WHEN** o resultado `sd3-2026-11-12` aponta a leitura 2 e a leitura 2 do roteiro da ERIC
  passa a ter outro `estado`
- **THEN** a situação calculada dos elementos acompanha o `estado` novo, sem alteração do
  resultado nem do selo
