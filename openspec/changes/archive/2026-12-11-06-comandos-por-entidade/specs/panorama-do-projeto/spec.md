## MODIFIED Requirements

### Requirement: Pendências dos artefatos e pendências registradas
O panorama SHALL distinguir as pendências dos artefatos, derivadas por `projeto mostrar --pendencias`,
das pendências registradas no arquivo de `[gestao] pendencias`, e MUST NOT gravar nenhuma das duas.
Cada lista MUST ser apresentada com a sua origem; as registradas MUST ser identificadas pelo
`PDnn`.

#### Scenario: Duas listas
- **WHEN** há pendências de artefato e pendências registradas
- **THEN** a saída mostra as duas listas separadas, com os `PDnn` das registradas

#### Scenario: Backlog intacto
- **WHEN** o panorama é executado
- **THEN** o arquivo de `[gestao] pendencias` permanece inalterado
