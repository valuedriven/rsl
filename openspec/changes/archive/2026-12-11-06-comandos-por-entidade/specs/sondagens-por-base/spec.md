## MODIFIED Requirements

### Requirement: Roteiro escrito no procedimento
O procedimento gerado SHALL trazer, na tabela de sintaxe da §1, a coluna "Sondagem", com o
`SDn` ou o motivo de `sem_sondagem`. Quando houver sondagem sem resultado registrado que não
bloqueie a base, a §7 SHALL trazer a subseção `### Sondagens a executar`, só com essas
sondagens, aberta pela linha fixa de segurança: uma consulta por vez, sem nova tentativa
automática, parada diante de captcha, aviso de atividade atípica ou bloqueio. As sondagens
SHALL vir na ordem de `depende_de` e, dentro dela, na ordem do `id`. Dependência de sondagem
registrada SHALL aparecer como "SDn (registrada)". A sondagem que sustenta capacidade usada
sem lastro não integra procedimento gerado — a base reprova na geração — e o roteiro dela
sai por `buscas sondar --base <base> --sondagem SDn`, ou pela folha de sessão (`--folha`).

#### Scenario: Ordem por dependência
- **WHEN** a SD1 depende da SD4
- **THEN** a SD4 aparece antes da SD1 no roteiro

#### Scenario: Sondagem pendente que não bloqueia
- **WHEN** uma base tem sondagens registradas e uma sem resultado que não sustenta
  capacidade usada pela estratégia
- **THEN** `### Sondagens a executar`, na §7, traz só essa sondagem

#### Scenario: Sondagem que bloqueia a base
- **WHEN** a SD22 da ERIC sustenta `numero` e não tem resultado
- **THEN** `buscas gerar --base eric` reprova, e `buscas sondar --base eric --sondagem SD22` imprime o roteiro completo,
  sem gerar procedimento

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
7. o resultado registrado vigente, com a citação `(BDn/<id>)`, a data e a leitura, só no
   roteiro impresso de uma sondagem registrada.

O roteiro MUST NOT pedir evidência a guardar em arquivo: o que se registra é o resultado, por
`buscas sondar`.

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
  procedimento não gerado de novo reprova em `buscas validar`

#### Scenario: Resultado registrado no roteiro
- **WHEN** a SD1 da Scopus tem `sd1-2026-11-27` e a SD3 continua sem resultado
- **THEN** o procedimento gravado traz a SD1 na tabela das sondagens registradas, com
  `(BD2/sd1-2026-11-27)`, e a SD3 no roteiro, sem resultado

#### Scenario: Sem evidência a registrar
- **WHEN** o procedimento de qualquer base é gerado
- **THEN** nenhuma sondagem traz o bloco "Evidência a registrar"

### Requirement: Registro do resultado por comando
`python3 -m rsl buscas sondar --base <base> --sondagem <SDn>`, com `--retorno`, SHALL gravar, de forma atômica, o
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
- **THEN** o arquivo ganha o bloco com o resultado, e `buscas validar` não o reprova

#### Scenario: Ajuda do registro
- **WHEN** se executa `buscas sondar -h`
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
- **WHEN** se executa `buscas sondar --base eric --sondagem SD3 --retorno 0 --retorno 214 --leitura 2 --data-hora 2026-11-12T15:40`
- **THEN** o resultado é gravado no `sondagens.toml` da ERIC, e nenhum outro arquivo do
  projeto é criado ou alterado

#### Scenario: Mensagem da interface
- **WHEN** se registra a SD8 da ERIC com `--mensagem 2 "No results matched your query."`
- **THEN** a segunda consulta do resultado traz essa mensagem, ao lado do texto e do retorno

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
- **WHEN** se executa `buscas sondar --base eric --sondagem SD3 --retorno 0 --retorno 214 --leitura 2 --data-hora 2026-11-12T15:40`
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

### Requirement: Registro recusado sem lastro
`buscas sondar` MUST recusar a gravação, sem gravar, quando:
- a sigla não é base do protocolo, com o código USO;
- o roteiro não declara a sondagem, com PROTOCOLO_ILEGIVEL;
- o número de `--retorno` difere do número de consultas declaradas, com USO;
- a leitura não existe, com USO;
- falta `--data-hora`, com USO;
- `--mensagem` ou `--submetido` nomeia consulta que não existe, com USO;
- o arquivo de `--exportacao` não existe, com DADOS;
- o arquivo de `--exportacao` fica fora de `[temporarios] pasta`, com USO;
- se passa a opção retirada `--evidencia`, com USO;
- o bloco de resultados está fora da forma, ou algum resultado tem selo divergente, com
  DADOS.

#### Scenario: Sem evidência
- **WHEN** se executa `buscas sondar --base eric --sondagem SD3 --retorno 0 --retorno 214 --leitura 2 --data-hora 2026-11-12T15:40 --evidencia data/evidencia/sondagens/eric_sd3.md`
- **THEN** nada é gravado, e a saída tem o código USO e diz que o resultado registrado é a
  evidência da sondagem e que a exportação, se houver, vai em `--exportacao`

#### Scenario: Exportação em data/
- **WHEN** se executa `buscas sondar --base wos --sondagem SD8 ... --exportacao data/SD8.ris`
- **THEN** nada é gravado, e a saída tem o código USO e diz que a exportação fica em
  `[temporarios] pasta`

#### Scenario: Mensagem de consulta inexistente
- **WHEN** a SD3 da ERIC declara duas consultas e se passa `--mensagem 3 "..."`
- **THEN** nada é gravado, e a saída tem o código USO, nomeando a consulta 3

#### Scenario: Bloco adulterado
- **WHEN** um resultado da WoS foi editado à mão e se registra a SD9 da WoS
- **THEN** nada é gravado, e a saída tem o código DADOS, nomeando o resultado de selo
  divergente

### Requirement: Resultado registrado conferido
`buscas validar` MUST reprovar só aquela base quando um resultado do bloco de resultados:
- não tem um campo obrigatório;
- traz o campo retirado `evidencia`;
- repete o `id` na base;
- repete a `sondagem` na base;
- tem `sondagem` que não existe no roteiro da base;
- tem `leitura` que não é inteiro, ou fora das leituras declaradas;
- tem selo ausente ou divergente.

#### Scenario: Resultado de sondagem inexistente
- **WHEN** o bloco da ERIC tem um resultado com `sondagem = "SD99"`, e o roteiro da ERIC não
  tem SD99
- **THEN** `buscas validar` reprova a ERIC, nomeando o resultado e SD99

#### Scenario: Campo de evidência retirado
- **WHEN** um resultado da WoS traz `evidencia`
- **THEN** `buscas validar` reprova a WoS, nomeando o resultado e o campo retirado

#### Scenario: Resultado ainda não levado à fonte
- **WHEN** `sd3-2026-11-12` registra a leitura de estado `medicao` e o `adaptador.toml` da
  ERIC não foi editado
- **THEN** os elementos de SD3 já têm a situação `medicao` calculada, e `buscas validar` não
  reprova por isso: não há mudança a levar à fonte

#### Scenario: Citação de outro resultado
- **WHEN** a prosa da WoS cita `BD1/sd1-2026-11-25`, e o resultado vigente de SD1 é
  `sd1-2026-11-27`
- **THEN** `buscas validar` reprova a WoS, nomeando a citação que não resolve no bloco de
  resultados e o resultado vigente

#### Scenario: Resultado admitido
- **WHEN** o resultado tem todos os campos, leitura declarada e selo que confere
- **THEN** essa dimensão não reprova

### Requirement: Autoteste prova o roteiro e o registro
O autoteste SHALL provar, numa cópia, cada validação, recusa e conferência desta
capacidade, e cada caso MUST falhar com a validação ou a recusa correspondente desligada.

#### Scenario: Casos cobertos
- **WHEN** se executa `projeto validar --autoteste`
- **THEN** há caso para elemento sem sondagem nem situação, `nao_verificado` sem
  `sem_sondagem`, leitura inconclusiva ausente, ciclo em `depende_de`, ordem do roteiro,
  gravação de `buscas sondar` com o roteiro preservado byte a byte, bloco criado,
  registro sem arquivo de evidência, mensagem da interface, recusa com `--evidencia`, com
  número de retornos errado, com mensagem de consulta inexistente, com exportação fora dos
  temporários e com bloco adulterado, hash e contagens calculados da exportação, substituição
  da sondagem refeita, e, em `buscas validar`, resultado com sondagem inexistente, com `id`
  repetido ou fora da forma, com a mesma sondagem repetida, com leitura não inteira ou não
  declarada, com o campo `evidencia`, com selo divergente, com resultado fora do bloco, com
  exportação de SHA-256 divergente, e citação de sondagem válida, inexistente, de outra base
  e existente só no registro das execuções. Os casos de sondagem rodam sem o registro das
  execuções. Há caso também para consulta por referência igual ao bloco da seção 4,
  `mais_longa`, `sem_proximidade`, `metade`, cada referência inválida, consulta em prosa,
  consulta por referência que acompanha as strings alteradas, e texto resolvido no registro

#### Scenario: Exigência de evidência desligada
- **WHEN** a recusa da opção retirada `--evidencia` é desligada
- **THEN** o caso do registro com `--evidencia` falha

#### Scenario: Recusa da exportação fora dos temporários desligada
- **WHEN** a recusa de `--exportacao` fora de `[temporarios] pasta` é desligada
- **THEN** o caso da exportação em `data/` falha

#### Scenario: Conferência do hash desligada
- **WHEN** a reprovação do SHA-256 divergente é desligada
- **THEN** o caso da exportação alterada falha

#### Scenario: Conferência de consulta literal desligada
- **WHEN** a recusa de marca de referência em `texto` é desligada
- **THEN** o caso da consulta em prosa falha

#### Scenario: Reprovação do resultado não incorporado desligada
- **WHEN** o cálculo da situação a partir do resultado é desligado
- **THEN** o caso do resultado ainda não levado à fonte falha, porque o elemento volta a
  mostrar `nao_verificado`

#### Scenario: Preservação do roteiro desligada
- **WHEN** a gravação passa a reescrever o arquivo inteiro em vez de só o bloco
- **THEN** o caso do roteiro preservado byte a byte falha

### Requirement: Resultado de sondagem em arquivo próprio
O resultado registrado de sondagem SHALL ficar só no bloco de resultados do `sondagens.toml`
da base, com no máximo um resultado por sondagem. Nenhum outro arquivo do projeto SHALL
guardar resultado de sondagem.

#### Scenario: Arquivo de sondagens ausente
- **WHEN** nenhum `sondagens.toml` tem bloco de resultados e se executa `buscas validar` ou
  `buscas gerar`
- **THEN** nenhuma base reprova por isso, e o roteiro sai sem resultado registrado

#### Scenario: Resultado repetido da mesma sondagem
- **WHEN** o bloco da Scopus tem dois resultados de SD1
- **THEN** `buscas validar` reprova a Scopus, nomeando a sondagem repetida

#### Scenario: Arquivo antigo de sondagens
- **WHEN** existe `sondagens.json` em `[execucao] pasta`, fora da pasta de uma base
- **THEN** `projeto validar --configuracao` reprova, nomeando o arquivo, porque o resultado de sondagem fica
  no `sondagens.toml` da pasta da base (`[execucao] buscas`)

### Requirement: Conferência das sondagens isolada do registro das execuções
A conferência dos resultados de sondagem, das citações de sondagem e da exportação das
sondagens SHALL ler só o `sondagens.toml` e o `adaptador.toml` da base e a exportação em
`[temporarios] pasta`. O resultado dela MUST NOT mudar com a presença, a ausência ou a
validade do registro das execuções (`execucoes.toml` da pasta da base), e o problema desse
registro MUST NOT ser atribuído às sondagens. O `id` de cada resultado SHALL ter a forma de
resultado de sondagem que a gramática declara; fora dela, reprova só aquela base.

#### Scenario: Registro das execuções ausente
- **WHEN** nenhuma base tem `execucoes.toml` e os resultados de sondagem estão em forma
- **THEN** `buscas validar` não relata problema de sondagem, e a ausência do registro das
  execuções não reprova

#### Scenario: Id fora da forma
- **WHEN** um resultado da WoS tem `id = "EX9"`
- **THEN** `buscas validar` reprova a WoS, nomeando o resultado e a forma exigida

### Requirement: Exportação de sondagem identificada por hash
A exportação usada numa sondagem SHALL ficar em `[temporarios] pasta`, fora do controle de
versão. O resultado registrado SHALL guardar, em `exportacao`, o nome do arquivo, o SHA-256 e
as contagens calculadas pelo comando: registros, com título, com resumo, com palavras-chave e
com DOI. `buscas validar` MUST reprovar a base quando o arquivo existe e o SHA-256 difere; a
ausência do arquivo não reprova.

#### Scenario: Exportação registrada
- **WHEN** se registra a SD8 da WoS com `--exportacao tmp/sondagens/wos/SD8_2026-11-25T1912.ris`
- **THEN** o resultado traz o nome do arquivo, o SHA-256 e as contagens calculadas dele, e o
  arquivo não entra no controle de versão

#### Scenario: Arquivo ausente num clone
- **WHEN** o resultado de SD8 traz `exportacao` e o arquivo não existe em `[temporarios] pasta`
- **THEN** `buscas validar` não reprova por isso

#### Scenario: Arquivo alterado
- **WHEN** o arquivo nomeado em `exportacao` existe e o SHA-256 dele difere do registrado
- **THEN** `buscas validar` reprova a WoS, nomeando o resultado e o arquivo

### Requirement: Sondagens registradas em tabela
A §7 do procedimento gerado SHALL trazer a subseção `### Sondagens registradas`, quando
houver sondagem com resultado registrado, com uma linha por sondagem: sondagem, objetivo,
leitura, conclusão e estado da leitura e a citação `(BDn/<id>)`. A subseção SHALL remeter a
`buscas sondar --base <base> --sondagem SDn` para o roteiro completo.

#### Scenario: Linha da sondagem registrada
- **WHEN** a SD1 da ERIC tem `sd1-2026-11-26` com a leitura 1
- **THEN** a tabela da §7 traz SD1, o objetivo, a leitura 1, a conclusão e o estado dessa
  leitura e `(BD3/sd1-2026-11-26)`

#### Scenario: Nenhuma registrada
- **WHEN** nenhuma sondagem da base tem resultado registrado
- **THEN** o procedimento não tem a subseção `### Sondagens registradas`

### Requirement: Roteiro de sondagem registrada sob pedido
`buscas sondar --base <base> --sondagem SDn`, sem `--retorno`, SHALL imprimir o roteiro completo da sondagem,
na forma de cada sondagem no roteiro, com o resultado vigente, e MUST NOT gravar. Sondagem
inexistente na fonte da base MUST sair com USO, nomeando a sondagem e a base.

#### Scenario: Refazer uma sondagem
- **WHEN** se executa `buscas sondar --base eric --sondagem SD8`
- **THEN** a saída traz o roteiro completo da SD8 com o resultado vigente, e nenhum arquivo
  muda

#### Scenario: Sondagem inexistente
- **WHEN** se executa `buscas sondar --base eric --sondagem SD99`
- **THEN** o comando sai com USO, nomeando SD99 e a ERIC

### Requirement: Bloco de resultados delimitado no arquivo de sondagens
Os resultados registrados SHALL ficar, no `sondagens.toml` da base, num único bloco no fim
do arquivo, entre o marcador de início e o de fim que a gramática declara, como tabelas
`[[resultados]]`. Só `buscas sondar` grava o bloco; o restante do arquivo é o roteiro,
que o comando MUST preservar byte a byte. Marcador ausente com resultado presente, marcador
repetido ou fora de ordem, ou `[[resultados]]` fora do bloco, MUST reprovar a base com DADOS.

#### Scenario: Roteiro preservado
- **WHEN** se registra a SD9 da WoS e o roteiro do `sondagens.toml` tem comentários e
  alinhamento próprios
- **THEN** o arquivo muda só dentro do bloco de resultados

#### Scenario: Resultado fora do bloco
- **WHEN** o `sondagens.toml` da Scopus traz `[[resultados]]` antes do marcador de início
- **THEN** `buscas validar` reprova a Scopus com DADOS, nomeando a linha

#### Scenario: Base sem resultado
- **WHEN** o `sondagens.toml` da BRAPCI não tem bloco de resultados
- **THEN** nenhuma sondagem da BRAPCI tem resultado, e a leitura não reprova por isso

### Requirement: Resultado selado pelo comando
Cada resultado SHALL trazer `selo`, o SHA-256 da forma canônica dos seus demais campos,
calculado por `buscas sondar`. `buscas validar` MUST reprovar a base cujo resultado
tem selo ausente ou divergente, nomeando o resultado e dizendo que o resultado se refaz por
`buscas sondar`, e não à mão.

#### Scenario: Retorno editado à mão
- **WHEN** o retorno da consulta 2 de `sd1-2026-11-25` da WoS é alterado à mão
- **THEN** `buscas validar` reprova a WoS, nomeando `sd1-2026-11-25`

#### Scenario: Selo desligado
- **WHEN** a reprovação do selo divergente é desligada no autoteste
- **THEN** o caso do retorno editado à mão falha

### Requirement: Roteiro e registro no mesmo comando
`buscas sondar --base <base> --sondagem <SDn>` SHALL imprimir o roteiro quando chamado sem `--retorno` e
registrar o resultado quando chamado com `--retorno`. Sem `--retorno`, as opções próprias do
registro (`--leitura`, `--data-hora`, `--conferido`, `--mensagem`, `--submetido`,
`--exportacao`, `--observacao`) MUST sair com USO, sem gravar, nomeando a opção. Sem `SDn`,
o comando SHALL exigir `--folha` ou `--lote`, com USO.

#### Scenario: Roteiro antes da sondagem
- **WHEN** se executa `buscas sondar --base wos --sondagem SD9`
- **THEN** a saída traz o roteiro da SD9 sem resultado, e nenhum arquivo muda

#### Scenario: Opção de registro sem retorno
- **WHEN** se executa `buscas sondar --base wos --sondagem SD9 --leitura 1 --data-hora 2026-12-02T10:00`
- **THEN** a saída tem o código USO, nomeando `--leitura` e `--data-hora`, e nada é gravado

#### Scenario: Sigla sem sondagem nem lote
- **WHEN** se executa `buscas sondar --base wos`
- **THEN** a saída tem o código USO e nomeia `SDn`, `--folha` e `--lote`

### Requirement: Leitura calculada no registro
Quando toda leitura não inconclusiva da sondagem declara `relacao`, `buscas sondar` SHALL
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
- **WHEN** a SD3 da ERIC tem relações nas leituras e se executa `buscas sondar --base eric --sondagem SD3 --retorno 0 --retorno 214 --data-hora 2026-11-12T15:40`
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
`buscas sondar --base <base> --folha [<SDn> ...]` SHALL gravar, no arquivo de
`[saidas] folha_sondagens` da pasta de `[saidas]`, a folha de sessão da base: para cada
sondagem pedida ou, sem `SDn`, para cada sondagem sem resultado registrado, na ordem das
dependências (`depende_de` e, dentro dela, o `id`), o texto de cada consulta e os campos a preencher
(`retorno`, `mensagem`, `submetido`, `data_hora`, `leitura`, `conferido`, `exportacao`,
`observacao`), com o texto de `conferir` de cada leitura. O comando MUST NOT alterar a pasta
da base. Folha existente MUST NOT ser sobrescrita sem `--substituir`, com USO. A chave
`[saidas] folha_sondagens` ausente MUST terminar com CONFIGURACAO, nomeando-a.

#### Scenario: Folha das pendentes
- **WHEN** a BRAPCI não tem resultado registrado e se executa `buscas sondar --base brapci --folha`
- **THEN** a folha traz todas as sondagens da BRAPCI na ordem das dependências, e o
  `sondagens.toml` não muda

#### Scenario: Folha preenchida protegida
- **WHEN** a folha da BRAPCI existe e se executa `buscas sondar --base brapci --folha`
- **THEN** nada é gravado, e a saída tem o código USO e nomeia `--substituir`

### Requirement: Registro em lote
`buscas sondar --base <base> --lote <arquivo>` SHALL registrar cada sondagem preenchida da folha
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

### Requirement: Autoteste prova a restrição às sementes
O autoteste SHALL provar, numa cópia, a composição e cada recusa da restrição às sementes, e
cada caso MUST falhar com a composição ou a recusa correspondente desligada.

#### Scenario: Casos cobertos
- **WHEN** se executa `projeto validar --autoteste`
- **THEN** há caso para o grupo com expressão e transformação, o controle só com as sementes,
  a semente sem DOI fora do grupo, o grupo que acompanha o arquivo de sementes alterado, o
  texto resolvido no registro, e cada recusa dos requisitos "Restrição às sementes sem lastro reprova" e "Forma da
  consulta com sementes reprova"

#### Scenario: Exclusão da semente sem DOI desligada
- **WHEN** a semente sem DOI deixa de ser excluída do grupo
- **THEN** o caso da semente sem DOI falha

#### Scenario: Recusa da base sem modelo desligada
- **WHEN** a recusa de `sementes = true` sem `[composicao] doi` é desligada
- **THEN** o caso da BRAPCI sem modelo falha
