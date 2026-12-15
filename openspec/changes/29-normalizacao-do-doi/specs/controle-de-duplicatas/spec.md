## MODIFIED Requirements

### Requirement: Identidade por identificador exato
A duplicata SHALL ser reconhecida pela chave de deduplicação: o DOI normalizado quando houver;
sem DOI, o título normalizado. O DOI normalizado SHALL ser o DOI em caixa baixa, sem o prefixo de
URL do DOI (`https://doi.org/`, `http://dx.doi.org/`) nem `doi:`, a mesma forma usada na junção
das sementes com o Zotero e na recuperação das sementes. Dois registros com DOI diferente MUST
NOT ser tratados como o mesmo estudo, ainda que o título coincida. Registro sem DOI e sem título
MUST NOT ser agrupado com outro; fica como registro distinto e é relatado.

#### Scenario: Mesmo DOI em duas bases
- **WHEN** a WoS e a Scopus trazem o mesmo DOI
- **THEN** os dois registros são o mesmo estudo, e o segundo é duplicata

#### Scenario: Mesmo DOI com e sem prefixo
- **WHEN** uma base traz `10.1111/EXSY.12246` e outra traz `https://doi.org/10.1111/exsy.12246`
- **THEN** os dois registros são o mesmo estudo, e o segundo é duplicata

#### Scenario: DOI com prefixo e semente sem prefixo
- **WHEN** a exportação traz `doi:10.1/a` e a semente tem `10.1/A`
- **THEN** a chave de deduplicação do registro é a mesma calculada para a semente

#### Scenario: Sem DOI, mesmo título
- **WHEN** dois registros não têm DOI e têm o mesmo título normalizado
- **THEN** são o mesmo estudo, e o segundo é duplicata

#### Scenario: Títulos iguais, DOIs diferentes
- **WHEN** dois registros têm o mesmo título e DOIs diferentes
- **THEN** não são fundidos, e o par fica como dois registros

#### Scenario: Sem DOI e sem título
- **WHEN** um registro não tem DOI nem título
- **THEN** ele não é agrupado com outro registro e o relato o nomeia

## ADDED Requirements

### Requirement: Autoteste prova a normalização da chave
O autoteste SHALL provar, com registros sintéticos, que o DOI com prefixo de URL e com `doi:` dá a
mesma chave do DOI sem prefixo, e que, se a chave voltasse a comparar só em caixa baixa, o caso
falharia.

#### Scenario: Normalização desligada
- **WHEN** o autoteste troca a normalização da chave por caixa baixa apenas
- **THEN** o caso do mesmo DOI com e sem prefixo falha
