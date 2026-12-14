## ADDED Requirements

### Requirement: Indicador sem exportação no cache
Indicador que lê os registros de uma execução cuja exportação não está no cache MUST NOT
trazer valor, numerador nem leitura da regra, e SHALL nomear as execuções sem exportação e o
comando que a reobtém. A marca `defasado`, quando também couber, SHALL ser mantida. A ausência
da exportação MUST NOT ser lida como zero registro.

#### Scenario: Cache ausente
- **WHEN** a recuperação das sementes da WoS lê execuções vigentes cujas exportações não
  estão no cache
- **THEN** o indicador sai não medido, sem valor, e nomeia as execuções sem exportação e o
  comando de reobtenção

#### Scenario: Cache ausente e texto defasado
- **WHEN** a execução da EB4 da Scopus tem texto diferente do vigente e a exportação não está
  no cache
- **THEN** o indicador sai `defasado`, sem valor, nomeando a execução defasada e a exportação
  ausente

#### Scenario: Autoteste da exportação ausente
- **WHEN** o autoteste remove do cache a exportação de uma execução vigente
- **THEN** a recuperação das sementes sai sem valor; com a regra desligada, sai com valor zero
  e o caso falha
