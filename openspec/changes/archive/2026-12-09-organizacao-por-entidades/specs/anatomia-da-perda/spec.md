## MODIFIED Requirements

### Requirement: Resultado gravado
Com resultado aceito, o comando SHALL gravar `[saidas] anatomia` (`anatomia_<base>.csv`),
com uma linha por semente diagnosticada (identificador, DOI, presença em cada nível e causa),
e `[saidas] anatomia_consultas` (`anatomia_consultas_<base>.csv`), com cada nível: texto,
origem (submetido ou execução), retorno, arquivo e data e hora. Os dois arquivos são saída
regenerável, gravada na pasta de `[saidas]`, fora do controle de versão.

#### Scenario: Arquivos gravados
- **WHEN** o diagnóstico da Scopus é aceito
- **THEN** a saída de `[saidas] anatomia` da Scopus tem uma linha por semente diagnosticada, e
  a saída de `[saidas] anatomia_consultas` da Scopus tem uma linha por nível, com o texto submetido
