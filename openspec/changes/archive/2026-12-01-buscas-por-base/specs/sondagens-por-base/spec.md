# Spec Delta

## ADDED Requirements

### Requirement: Bloco de resultados delimitado no arquivo de sondagens
Os resultados registrados SHALL ficar, no `sondagens.toml` da base, num único bloco no fim
do arquivo, entre o marcador de início e o de fim que a gramática declara, como tabelas
`[[resultados]]`. Só `sondagens registrar` grava o bloco; o restante do arquivo é o roteiro,
que o comando MUST preservar byte a byte. Marcador ausente com resultado presente, marcador
repetido ou fora de ordem, ou `[[resultados]]` fora do bloco, MUST reprovar a base com DADOS.

#### Scenario: Roteiro preservado
- **WHEN** se registra a SD9 da WoS e o roteiro do `sondagens.toml` tem comentários e
  alinhamento próprios
- **THEN** o arquivo muda só dentro do bloco de resultados

#### Scenario: Resultado fora do bloco
- **WHEN** o `sondagens.toml` da Scopus traz `[[resultados]]` antes do marcador de início
- **THEN** `dados conferir` reprova a Scopus com DADOS, nomeando a linha

#### Scenario: Base sem resultado
- **WHEN** o `sondagens.toml` da BRAPCI não tem bloco de resultados
- **THEN** nenhuma sondagem da BRAPCI tem resultado, e a leitura não reprova por isso

### Requirement: Resultado selado pelo comando
Cada resultado SHALL trazer `selo`, o SHA-256 da forma canônica dos seus demais campos,
calculado por `sondagens registrar`. `dados conferir` MUST reprovar a base cujo resultado
tem selo ausente ou divergente, nomeando o resultado e dizendo que o resultado se refaz por
`sondagens registrar`, e não à mão.

#### Scenario: Retorno editado à mão
- **WHEN** o retorno da consulta 2 de `sd1-2026-11-25` da WoS é alterado à mão
- **THEN** `dados conferir` reprova a WoS, nomeando `sd1-2026-11-25`

#### Scenario: Selo desligado
- **WHEN** a reprovação do selo divergente é desligada no autoteste
- **THEN** o caso do retorno editado à mão falha

## MODIFIED Requirements

### Requirement: Elemento não verificado aponta sondagem
Todo elemento de `[[sintaxe]]` e toda regra de `[[regras_de_montagem]]` SHALL ter um destes
campos:
- `sondagem`, que aponta uma sondagem existente que o lista em `elementos`, e então a
  situação é calculada (`estado-calculado-da-sintaxe`);
- `situacao` declarada; na situação `nao_verificado`, com `sem_sondagem`, que dá o motivo,
  por exemplo "não se usa".

A falta dos dois, ou `nao_verificado` declarado sem `sem_sondagem`, MUST reprovar a base com
PROTOCOLO_ILEGIVEL. A sondagem que não lista nenhum elemento SHALL ser relatada, sem reprovar.

#### Scenario: Elemento sem teste
- **WHEN** o elemento "Tratamento de diacríticos" da WoS não tem `sondagem` nem `situacao`
- **THEN** a leitura da WoS reprova, nomeando o elemento

#### Scenario: Elemento dispensado com motivo
- **WHEN** o elemento "Truncamento `*`" da BRAPCI é `nao_verificado` com `sem_sondagem =
  "não se usa"`
- **THEN** essa dimensão não reprova, e a §1 mostra o motivo

### Requirement: Roteiro escrito no procedimento
O procedimento gerado SHALL trazer, na tabela de sintaxe da §1, a coluna "Sondagem", com o
`SDn` ou o motivo de `sem_sondagem`. Quando houver sondagem sem resultado registrado, a §7
SHALL trazer a subseção `### Sondagens a executar`, só com essas sondagens, aberta pela linha
fixa de segurança: uma consulta por vez, sem nova tentativa automática, parada diante de
captcha, aviso de atividade atípica ou bloqueio. As sondagens SHALL vir na ordem de
`depende_de` e, dentro dela, na ordem do `id`. Dependência de sondagem registrada SHALL
aparecer como "SDn (registrada)".

#### Scenario: Ordem por dependência
- **WHEN** a SD1 depende da SD4
- **THEN** a SD4 aparece antes da SD1 no roteiro

#### Scenario: Sondagem registrada fora do roteiro
- **WHEN** a ERIC tem 21 sondagens e 20 delas têm resultado registrado
- **THEN** `### Sondagens a executar`, na §7, traz só a sondagem sem resultado

### Requirement: Registro do resultado por comando
`python3 -m rsl sondagens registrar <sigla> <SDn>` SHALL gravar, de forma atômica, o
resultado de uma sondagem no bloco de resultados do `sondagens.toml` da base, criando o bloco
quando não existe. O registro da mesma sondagem SHALL substituir o resultado anterior.
Recebe `--retorno` uma vez por consulta declarada, na ordem, `--leitura` (número da leitura
observada), `--data-hora` ISO 8601 obrigatório e, opcionais, `--submetido <k> <texto>`,
`--mensagem <k> <texto>` (mensagem exibida pela interface na consulta k), `--exportacao
<arquivo>` e `--observacao`. O resultado registrado é a evidência da sondagem: nenhum arquivo
de transcrição o acompanha.

#### Scenario: Registro criado pelo comando
- **WHEN** o `sondagens.toml` da ERIC não tem bloco de resultados e se registra a SD1
- **THEN** o arquivo ganha o bloco com o resultado, e `dados conferir` não o reprova

#### Scenario: Ajuda do registro
- **WHEN** se executa `sondagens registrar -h`
- **THEN** a ajuda mostra os argumentos e diz que `--data-hora` é obrigatório porque o
  registro costuma ser posterior à sondagem

#### Scenario: Sondagem refeita substitui a anterior
- **WHEN** a Scopus já tem `sd1-2026-11-25` e se registra a SD1 de novo em 2026-11-27
- **THEN** o bloco da Scopus passa a ter um único resultado de SD1, com o id
  `sd1-2026-11-27`, e o anterior não é conservado

#### Scenario: Refeita no mesmo dia
- **WHEN** se registra a SD1 de novo na mesma data do resultado vigente
- **THEN** o resultado é substituído e mantém o id do vigente: `sd1-<data>`, ou o id com
  sufixo, quando é esse o vigente (`sd1-2026-11-25-2`), porque a prosa da fonte pode citá-lo

#### Scenario: Registro sem arquivo de evidência
- **WHEN** se executa `sondagens registrar eric SD3 --retorno 0 --retorno 214 --leitura 2
  --data-hora 2026-11-12T15:40`
- **THEN** o resultado é gravado no `sondagens.toml` da ERIC, e nenhum outro arquivo do
  projeto é criado ou alterado

#### Scenario: Mensagem da interface
- **WHEN** se registra a SD8 da ERIC com `--mensagem 2 "No results matched your query."`
- **THEN** a segunda consulta do resultado traz essa mensagem, ao lado do texto e do retorno

### Requirement: Forma do resultado registrado
O resultado gravado SHALL ter `id` (`sd<n>-<data>`), `sondagem`, `data_hora`, `consultas`
(texto submetido, retorno e, quando houver, mensagem da interface de cada uma), `leitura` (o
número da leitura observada), `observacao` e `selo`, e, quando houver exportação,
`exportacao`. O resultado e o estado da leitura SHALL ser lidos do roteiro no momento do
cálculo, e não copiados para o resultado. O texto submetido de uma consulta por referência
SHALL ser o literal resolvido no momento do registro, salvo `--submetido`. Ao terminar, o
comando SHALL exibir a citação `BDn/<id>` e, por elemento da sondagem e por capacidade que
ele sustenta, a situação e o estado calculados. O comando MUST NOT alterar o roteiro, o
`adaptador.toml` nem o `estrategia.toml`.

#### Scenario: Sondagem já feita registrada depois
- **WHEN** se executa `sondagens registrar eric SD3 --retorno 0 --retorno 214 --leitura 2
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

### Requirement: Registro recusado sem lastro
`sondagens registrar` MUST recusar a gravação, sem gravar, quando:
- a sigla não é base do protocolo, com o código USO;
- o roteiro não declara a sondagem, com PROTOCOLO_ILEGIVEL;
- o número de `--retorno` difere do número de consultas declaradas, com USO;
- a leitura não existe, com USO;
- falta `--data-hora`, com USO;
- `--mensagem` ou `--submetido` nomeia consulta que não existe, com USO;
- o arquivo de `--exportacao` não existe, com DADOS;
- o arquivo de `--exportacao` fica fora de `[dados] temporarios`, com USO;
- se passa a opção retirada `--evidencia`, com USO;
- o bloco de resultados está fora da forma, ou algum resultado tem selo divergente, com
  DADOS.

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

#### Scenario: Bloco adulterado
- **WHEN** um resultado da WoS foi editado à mão e se registra a SD9 da WoS
- **THEN** nada é gravado, e a saída tem o código DADOS, nomeando o resultado de selo
  divergente

### Requirement: Resultado registrado conferido
`dados conferir` MUST reprovar só aquela base quando um resultado do bloco de resultados:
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
- **THEN** `dados conferir` reprova a ERIC, nomeando o resultado e SD99

#### Scenario: Campo de evidência retirado
- **WHEN** um resultado da WoS traz `evidencia`
- **THEN** `dados conferir` reprova a WoS, nomeando o resultado e o campo retirado

#### Scenario: Resultado ainda não levado à fonte
- **WHEN** `sd3-2026-11-12` registra a leitura de estado `medicao` e o `adaptador.toml` da
  ERIC não foi editado
- **THEN** os elementos de SD3 já têm a situação `medicao` calculada, e `dados conferir` não
  reprova por isso: não há mudança a levar à fonte

#### Scenario: Citação de outro resultado
- **WHEN** a prosa da WoS cita `BD1/sd1-2026-11-25`, e o resultado vigente de SD1 é
  `sd1-2026-11-27`
- **THEN** `dados conferir` reprova a WoS, nomeando a citação que não resolve no bloco de
  resultados e o resultado vigente

#### Scenario: Resultado admitido
- **WHEN** o resultado tem todos os campos, leitura declarada e selo que confere
- **THEN** essa dimensão não reprova

### Requirement: Autoteste prova o roteiro e o registro
O autoteste SHALL provar, numa cópia, cada validação, recusa e conferência desta
capacidade, e cada caso MUST falhar com a validação ou a recusa correspondente desligada.

#### Scenario: Casos cobertos
- **WHEN** se executa `projeto autoteste`
- **THEN** há caso para elemento sem sondagem nem situação, `nao_verificado` sem
  `sem_sondagem`, leitura inconclusiva ausente, ciclo em `depende_de`, ordem do roteiro,
  gravação de `sondagens registrar` com o roteiro preservado byte a byte, bloco criado,
  registro sem arquivo de evidência, mensagem da interface, recusa com `--evidencia`, com
  número de retornos errado, com mensagem de consulta inexistente, com exportação fora dos
  temporários e com bloco adulterado, hash e contagens calculados da exportação, substituição
  da sondagem refeita, e, em `dados conferir`, resultado com sondagem inexistente, com `id`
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
- **WHEN** a recusa de `--exportacao` fora de `[dados] temporarios` é desligada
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
- **WHEN** nenhum `sondagens.toml` tem bloco de resultados e se executa `dados conferir` ou
  `procedimentos gerar`
- **THEN** nenhuma base reprova por isso, e o roteiro sai sem resultado registrado

#### Scenario: Resultado repetido da mesma sondagem
- **WHEN** o bloco da Scopus tem dois resultados de SD1
- **THEN** `dados conferir` reprova a Scopus, nomeando a sondagem repetida

#### Scenario: Arquivo antigo de sondagens
- **WHEN** existe `data/sondagens.json`
- **THEN** `dados conferir` reprova, nomeando o arquivo, porque a pasta dos registros não
  tem mais chave de sondagens

### Requirement: Conferência das sondagens isolada do registro das execuções
A conferência dos resultados de sondagem, das citações de sondagem e da exportação das
sondagens SHALL ler só o `sondagens.toml` e o `adaptador.toml` da base e a exportação em
`[dados] temporarios`. O resultado dela MUST NOT mudar com a presença, a ausência ou a
validade do registro das execuções (`[dados] registro`), e o problema desse registro MUST NOT
ser atribuído às sondagens. O `id` de cada resultado SHALL ter a forma de resultado de
sondagem que a gramática declara; fora dela, reprova só aquela base.

#### Scenario: Registro das execuções ausente
- **WHEN** `data/consulta_bases.json` não existe e os resultados de sondagem estão em forma
- **THEN** `dados conferir` não relata problema de sondagem; o único problema é a falta do
  registro das execuções

#### Scenario: Id fora da forma
- **WHEN** um resultado da WoS tem `id = "EX9"`
- **THEN** `dados conferir` reprova a WoS, nomeando o resultado e a forma exigida

### Requirement: Sondagens registradas em tabela
A §7 do procedimento gerado SHALL trazer a subseção `### Sondagens registradas`, quando
houver sondagem com resultado registrado, com uma linha por sondagem: sondagem, objetivo,
leitura, conclusão e estado da leitura e a citação `(BDn/<id>)`. A subseção SHALL remeter a
`procedimentos gerar <sigla> --sondagem SDn` para o roteiro completo.

#### Scenario: Linha da sondagem registrada
- **WHEN** a SD1 da ERIC tem `sd1-2026-11-26` com a leitura 1
- **THEN** a tabela da §7 traz SD1, o objetivo, a leitura 1, a conclusão e o estado dessa
  leitura e `(BD3/sd1-2026-11-26)`

#### Scenario: Nenhuma registrada
- **WHEN** nenhuma sondagem da base tem resultado registrado
- **THEN** o procedimento não tem a subseção `### Sondagens registradas`
