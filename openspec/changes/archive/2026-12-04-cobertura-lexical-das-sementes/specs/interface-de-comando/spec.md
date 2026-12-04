# Spec Delta

## ADDED Requirements

### Requirement: Ajuda do ensaio seco com cobertura lexical
A ajuda de `aderencia ensaiar` SHALL nomear o bloco de cobertura lexical das sementes pelas
facetas âncora e SHALL dizer que a medida é distinta da aderência de `aderencia medir` e que
o comando não grava arquivo.

#### Scenario: Ajuda do ensaio
- **WHEN** se executa `python3 -m rsl aderencia ensaiar -h`
- **THEN** a ajuda nomeia a cobertura lexical e a distinção para a aderência

#### Scenario: Ensaio seco com cobertura lexical
- **WHEN** se executa `python3 -m rsl aderencia ensaiar`
- **THEN** o bloco de cobertura lexical é impresso e nenhum arquivo é gravado
