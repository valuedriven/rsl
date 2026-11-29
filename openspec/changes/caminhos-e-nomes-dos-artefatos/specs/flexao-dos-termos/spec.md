# Spec Delta

## MODIFIED Requirements

### Requirement: Exceções declaradas pelo pesquisador
O arquivo de exceções, localizado por `[dados] flexoes` do `config.toml`, SHALL
declarar, por termo e idioma, uma de três exceções: `irregular`, com as formas de plural;
`nao_contavel`, sem plural; ou `vetada`, com a forma que a regra produziria e que não se
usa. Toda exceção SHALL ter `origem`, que é a fonte ou a decisão que a sustenta. A exceção
prevalece sobre a regra.

#### Scenario: Plural irregular
- **WHEN** o arquivo declara `thesaurus`, en, `irregular`, com `thesauri` e `thesauruses`
- **THEN** a flexão de `thesaurus` produz essas duas formas, e nenhuma outra

#### Scenario: Não contável
- **WHEN** o arquivo declara `education`, en, `nao_contavel`
- **THEN** `education` entra no bloco sem plural, e a conferência não o aponta como termo só
  no singular
