# Spec Delta

## ADDED Requirements

### Requirement: Ação corretiva por achado
Cada achado de `projeto avaliar` SHALL trazer, ao lado da classe de conserto, a ação corretiva,
sem corte de texto, na forma textual, no JSON e no retrato. A do achado de verificação
automática SHALL ser a dos problemas que ela relatou. A rubrica reprovada SHALL trazer ação que
nomeie o arquivo da avaliação.

#### Scenario: Filtro por seção
- **WHEN** `projeto avaliar --secao busca` reprova
- **THEN** o bloco `AÇÕES CORRETIVAS` traz só as ações dos achados dessa seção

### Requirement: Ação corretiva da métrica
A ação da métrica defasada SHALL nomear as execuções defasadas e mandar reexecutá-las,
importá-las e remedir. A da métrica vigente fora do limiar SHALL mandar diagnosticar a causa,
com o comando ou a skill.

#### Scenario: Recuperação defasada
- **WHEN** a recuperação das sementes reprova porque a `EB4` da WoS e da Scopus tem texto
  diferente do vigente
- **THEN** a ação nomeia `wos EB4` e `scopus EB4`, `buscas importar` e `indicadores medir`, e
  diz que a execução nas bases é do pesquisador

#### Scenario: Recuperação vigente abaixo do limiar
- **WHEN** a recuperação, medida sobre execuções vigentes, fica abaixo do limiar
- **THEN** a ação manda diagnosticar a perda com `indicadores diagnosticar`, e não reexecutar a
  busca
