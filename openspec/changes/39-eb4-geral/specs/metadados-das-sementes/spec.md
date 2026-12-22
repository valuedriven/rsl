## ADDED Requirements

### Requirement: Composição da geral e da restrição no ensaio
`termos ensaiar` SHALL relatar, para a geral e para a restrição às complementares (a união das
expressões complementares), cada uma com a composição de facetas declarada no protocolo, quantas
sementes a satisfazem só pelo título e quantas pelos três campos juntos, com a lista das que não
a satisfazem. O relato SHALL dizer que é dry run sobre a cópia do Zotero, que as palavras-chave
vêm da OpenAlex, e não da base, e que a composição ignora a proximidade e os campos que cada
base indexa.

#### Scenario: Contagem da geral e da restrição
- **WHEN** o ensaio termina
- **THEN** a saída traz as duas contagens da geral e as duas da restrição, cada uma com o
  total de sementes, e a ressalva sobre a origem das palavras-chave

#### Scenario: Composições lidas do protocolo
- **WHEN** o protocolo declara uma geral e duas complementares
- **THEN** o ensaio imprime a composição da geral ao lado da união das complementares, lidas do
  protocolo, e não fixadas no código

#### Scenario: Semente que a restrição perderia
- **WHEN** uma semente satisfaz a composição da geral e não a de nenhuma complementar
- **THEN** o ensaio a lista entre as que a restrição não alcança, e a lista indica as facetas
  não âncora sem termo na semente

## REMOVED Requirements

### Requirement: Composição da executada e da expressão de controle no ensaio
**Reason**: Não há expressão de controle; o ensaio passa a comparar a executada com a restrição.
**Migration**: "Composição da geral e da restrição no ensaio".
