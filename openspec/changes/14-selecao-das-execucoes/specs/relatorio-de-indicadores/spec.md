# Spec Delta

## MODIFIED Requirements

### Requirement: Execução defasada sinalizada
Indicador calculado sobre execução cujo texto registrado difere do texto vigente da expressão
na base SHALL sair marcado `defasado`, nomeando a execução, e MUST NOT ser comparado ao
limiar. Em expressão particionada, o texto vigente é o de qualquer uma das suas consultas na
fonte da base; execução sem texto registrado também é defasada.
Havendo indicador marcado `defasado`, `indicadores gerar` SHALL gravar o relatório com as
marcas e sair com OK: a defasagem não interrompe o processamento (decisão de 2026-12-12).


#### Scenario: Strings mudaram depois da execução
- **WHEN** o quadro terminológico mudou depois da execução da EB4 na Scopus
- **THEN** todo indicador da Scopus que lê essa execução — recuperação das sementes, calibração,
  sensibilidade, fração elegível da diferença e fidelidade — sai `defasado`, sem leitura da
  regra

#### Scenario: Expressão particionada
- **WHEN** a EB4 da ERIC é executada em quatro consultas e uma das execuções registradas tem
  texto que não é o de nenhuma consulta vigente da EB4
- **THEN** os indicadores da ERIC que leem essa execução saem `defasado`, nomeando-a

#### Scenario: Partição vigente
- **WHEN** cada execução registrada da EB4 da ERIC tem o texto de uma das consultas vigentes
- **THEN** nenhuma é marcada `defasado`

#### Scenario: Relatório com indicador defasado
- **WHEN** algum indicador do relatório sai `defasado`
- **THEN** `indicadores gerar` grava o relatório com a marca e o código é OK
