## MODIFIED Requirements

### Requirement: Corpus da deduplicação
O corpus da deduplicação SHALL ser o mesmo da derivação: só as execuções da versão ativa de
cada par base e expressão que o protocolo declara executada, com status válido e estado não
excluído. As execuções vencidas e expurgadas MUST NOT ser lidas, movidas nem contadas, e o
relato SHALL nomeá-las como deixadas de fora.

#### Scenario: Expressão de controle fora do corpus
- **WHEN** o mesmo estudo aparece na execução da executada e na da expressão de controle
- **THEN** a expressão de controle não é lida nem tocada no Zotero, o item da executada permanece, e os
  registros lidos da expressão de controle não entram na contagem dos únicos

#### Scenario: Versão vencida fora do corpus
- **WHEN** um par tem uma execução vencida e uma ativa, e o mesmo estudo aparece nas duas
- **THEN** a execução vencida não é lida nem tocada, e o relato a nomeia como deixada de fora

#### Scenario: Versão expurgada fora do corpus
- **WHEN** um par tem uma execução expurgada e uma ativa
- **THEN** a execução expurgada não é lida nem tocada, e o relato a nomeia como deixada de fora

## ADDED Requirements

### Requirement: Duplicatas preservadas no expurgo das versões vencidas
A subcoleção `duplicatas` MUST NOT ser movida para `obsoletas` nem apagada por `execucoes
expurgar`. O item que ela guarda MUST ser preservado, ainda que também pertença a coleção de
execução vencida, porque a reobtenção da versão ativa depende dele.

#### Scenario: Coleção de duplicatas intocada
- **WHEN** `execucoes expurgar --gravar` apaga as coleções vencidas
- **THEN** `duplicatas` continua na coleção das buscas, com os itens que tinha

#### Scenario: Duplicata compartilhada com coleção vencida
- **WHEN** um item está em `duplicatas` e numa coleção vencida a expurgar
- **THEN** o item permanece na biblioteca, e o relato nomeia `duplicatas`
