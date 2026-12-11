## ADDED Requirements

### Requirement: Sondagem declarada em roteiro executável
Cada `[[sondagens]]` da fonte da base SHALL ter os campos que a gramática declara: `id`
(`SDn`, em sequência por base), `elementos` (elementos de `[[sintaxe]]` ou regras de
`[[regras_de_montagem]]` da mesma fonte), `objetivo`, `pre_requisitos`, `consultas`,
`passos`, `observar` e `leituras`; `depende_de` é opcional. O campo ausente, o campo
desconhecido ou o elemento que não existe, MUST reprovar a base com
PROTOCOLO_ILEGIVEL, nomeando a sondagem e o campo.

#### Scenario: Elemento inexistente
- **WHEN** a SD2 da WoS aponta o elemento "Proximidade entre frases", que não está em
  `[[sintaxe]]`
- **THEN** a leitura da WoS reprova, nomeando SD2 e o elemento

#### Scenario: Campo fora do conjunto no roteiro
- **WHEN** a SD1 da WoS declara campo fora do conjunto
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando SD1 e o campo
  desconhecido

### Requirement: Registro de sondagem recusado sem lastro
`buscas sondar` MUST recusar a gravação, sem gravar, quando:
- a sigla não é base do protocolo, com o código USO;
- o roteiro não declara a sondagem, com PROTOCOLO_ILEGIVEL;
- o número de `--retorno` difere do número de consultas declaradas, com USO;
- a leitura não existe, com USO;
- falta `--data-hora`, com USO;
- `--mensagem` ou `--submetido` nomeia consulta que não existe, com USO;
- o arquivo de `--exportacao` não existe, com DADOS;
- o arquivo de `--exportacao` fica fora de `[temporarios] pasta`, com USO;
- se passa opção desconhecida, com USO;
- o bloco de resultados está fora da forma, ou algum resultado tem selo divergente, com
  DADOS.

#### Scenario: Opção desconhecida no registro
- **WHEN** se executa `buscas sondar --base eric --sondagem SD3 --retorno 0 --retorno 214 --leitura 2 --data-hora 2026-11-12T15:40 --inexistente x`
- **THEN** nada é gravado, e a saída tem o código USO e nomeia a opção como desconhecida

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

### Requirement: Resultado de sondagem registrado e conferido
`buscas validar` MUST reprovar só aquela base quando um resultado do bloco de resultados:
- não tem um campo obrigatório;
- traz campo desconhecido;
- repete o `id` na base;
- repete a `sondagem` na base;
- tem `sondagem` que não existe no roteiro da base;
- tem `leitura` que não é inteiro, ou fora das leituras declaradas;
- tem selo ausente ou divergente.

#### Scenario: Resultado de sondagem inexistente
- **WHEN** o bloco da ERIC tem um resultado com `sondagem = "SD99"`, e o roteiro da ERIC não
  tem SD99
- **THEN** `buscas validar` reprova a ERIC, nomeando o resultado e SD99

#### Scenario: Campo fora do conjunto no resultado
- **WHEN** um resultado da WoS traz campo fora do conjunto
- **THEN** `buscas validar` reprova a WoS, nomeando o resultado e o campo desconhecido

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

### Requirement: Autoteste prova o roteiro e o registro da sondagem
O autoteste SHALL provar, numa cópia, cada validação, recusa e conferência desta
capacidade, e cada caso MUST falhar com a validação ou a recusa correspondente desligada.

#### Scenario: Casos cobertos
- **WHEN** se executa `projeto validar --autoteste`
- **THEN** há caso para elemento sem sondagem nem situação, `nao_verificado` sem
  `sem_sondagem`, leitura inconclusiva ausente, ciclo em `depende_de`, ordem do roteiro,
  gravação de `buscas sondar` com o roteiro preservado byte a byte, bloco criado,
  mensagem da interface, recusa com opção desconhecida, com
  número de retornos errado, com mensagem de consulta inexistente, com exportação fora dos
  temporários e com bloco adulterado, hash e contagens calculados da exportação, substituição
  da sondagem refeita, e, em `buscas validar`, resultado com sondagem inexistente, com `id`
  repetido ou fora da forma, com a mesma sondagem repetida, com leitura não inteira ou não
  declarada, com campo desconhecido, com selo divergente, com resultado fora do bloco, com
  exportação de SHA-256 divergente, e citação de sondagem válida, inexistente, de outra base
  e existente só no registro das execuções. Os casos de sondagem rodam sem o registro das
  execuções. Há caso também para consulta por referência igual ao bloco da seção 4,
  `mais_longa`, `sem_proximidade`, `metade`, cada referência inválida, consulta em prosa,
  consulta por referência que acompanha as strings alteradas, e texto resolvido no registro

#### Scenario: Recusa de opção desconhecida desligada
- **WHEN** a recusa de opção desconhecida do registro é desligada
- **THEN** o caso do registro com opção desconhecida falha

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

### Requirement: Resultado de sondagem em arquivo da base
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

#### Scenario: Resultado de sondagem fora da pasta da base
- **WHEN** existe arquivo de resultado de sondagem em `[execucao] pasta`, fora da pasta de uma base
- **THEN** `projeto validar --configuracao` reprova, nomeando o arquivo, porque o resultado de sondagem fica
  no `sondagens.toml` da pasta da base (`[execucao] buscas`)

## REMOVED Requirements

### Requirement: Sondagem declarada como roteiro executável
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Sondagem declarada em roteiro executável», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Registro recusado sem lastro
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Registro de sondagem recusado sem lastro», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Resultado registrado conferido
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Resultado de sondagem registrado e conferido», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Autoteste prova o roteiro e o registro
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Autoteste prova o roteiro e o registro da sondagem», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Resultado de sondagem em arquivo próprio
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Resultado de sondagem em arquivo da base», com o texto vigente e as recusas como casos da recusa genérica.

## MODIFIED Requirements

### Requirement: Forma do resultado registrado
O resultado gravado SHALL ter `id` (`sd<n>-<data>`), `sondagem`, `data_hora`, `consultas`
(texto submetido, retorno e, quando houver, mensagem da interface de cada uma), `leitura` (o
número da leitura observada), `leitura_origem` (`calculada` ou `declarada`), `observacao` e
`selo`, e, quando houver exportação,
`exportacao`. `leitura_origem` é opcional no resultado gravado; o registro novo MUST gravá-lo. O resultado e o estado da leitura SHALL ser lidos do roteiro no momento do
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
