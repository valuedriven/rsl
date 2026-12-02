# Spec Delta

## MODIFIED Requirements

### Requirement: Semente casada com o item do Zotero pelo DOI
A leitura SHALL casar cada semente com o item da cópia da coleção que tem o mesmo DOI,
comparado em caixa baixa e sem prefixo de URL. DOI do arquivo de sementes sem item na cópia,
ou com mais de um item, MUST reprovar com DADOS, nomeando a semente e o DOI. Item da cópia
cujo DOI não está no arquivo de sementes SHALL ser relatado, sem reprovar.

#### Scenario: DOI sem item
- **WHEN** a semente SE19 tem um DOI que nenhum item da cópia traz
- **THEN** a leitura reprova com DADOS, nomeando SE19, o DOI e `sementes sincronizar --gravar`

#### Scenario: Item a mais na coleção
- **WHEN** a cópia traz o item de DOI `10.5220/0012471400003645`, que nenhuma semente cita
- **THEN** a leitura aprova, e `projeto pendencias` relata o item como fora do arquivo de
  sementes

#### Scenario: DOI com caixa ou prefixo diferente
- **WHEN** o arquivo traz `10.1111/EXSY.12246` e o item traz `https://doi.org/10.1111/exsy.12246`
- **THEN** a semente casa com o item
