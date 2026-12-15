## MODIFIED Requirements

### Requirement: Cópia local sem Zotero
No modo cache, sem resposta do Zotero, o subcomando SHALL calcular sobre o instantâneo das
sementes presente e relatá-lo não verificado, com a data da última verificação; MUST NOT tentar
de novo e MUST NOT sair com FONTE_EXTERNA por isso. O instantâneo ausente sem resposta do
Zotero MUST sair com DADOS, nomeando o arquivo e `sementes sincronizar --gravar`. As cópias de
execução, presentes ou ausentes, seguem em qualquer modo a exigência "Análises leem a cópia
conferida com o Zotero" de `acesso-ao-zotero`: a presente é usada não verificada e a ausente é
defasagem, nunca DADOS. `--copia` fora do modo cache continua sem acesso à rede e sem
conferência.

#### Scenario: Zotero indisponível
- **WHEN** o Zotero não responde e se executa uma análise no modo cache com as cópias presentes
- **THEN** a análise termina com o seu código normal e relata as cópias como não verificadas,
  com a data da última verificação

#### Scenario: Zotero indisponível sem cópia
- **WHEN** o Zotero não responde e o instantâneo das sementes de que o subcomando precisa não
  existe
- **THEN** o subcomando sai com DADOS, nomeando o arquivo e o comando que o grava

#### Scenario: Zotero indisponível sem cópia de execução
- **WHEN** o Zotero não responde e a cópia de uma execução lida não existe, no modo cache
- **THEN** o subcomando prossegue com as cópias presentes e registra a cópia ausente como
  defasagem, nomeando a execução e `buscas obter`, sem sair com DADOS

### Requirement: Estado do cache no panorama
`projeto mostrar` SHALL listar, sem acessar o Zotero, as cópias usadas sem verificação — o
instantâneo das sementes no modo cache e as cópias de execução em qualquer modo —, com a data
da última verificação e o comando que as renova; `--falhas` SHALL incluí-las.

#### Scenario: Não verificada no panorama
- **WHEN** a última leitura do instantâneo no modo cache foi feita sem resposta do Zotero
- **THEN** `projeto mostrar --falhas` lista o instantâneo como não verificado, com a data da
  última verificação e `sementes sincronizar --gravar`
