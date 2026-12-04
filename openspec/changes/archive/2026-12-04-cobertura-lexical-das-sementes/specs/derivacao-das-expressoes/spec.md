# Spec Delta

## MODIFIED Requirements

### Requirement: Facetas do instrumento de aderência vêm do protocolo
As facetas usadas por `aderencia ensaiar` SHALL vir das facetas lidas do protocolo, na ordem
declarada, e as âncoras SHALL vir da marca de âncora dessas facetas; o código MUST NOT
fixar a lista de facetas nem a de âncoras.

#### Scenario: Facetas lidas
- **WHEN** o protocolo declara FCT1 a FCT4
- **THEN** o instrumento usa FCT1 a FCT4, nessa ordem

#### Scenario: Âncoras lidas
- **WHEN** o protocolo marca FCT1 e FCT2 como âncoras
- **THEN** a cobertura lexical usa FCT1 e FCT1 AND FCT2, sem lista fixa no código
