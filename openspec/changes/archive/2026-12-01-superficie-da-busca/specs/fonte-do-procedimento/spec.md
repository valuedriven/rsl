# Spec Delta

## MODIFIED Requirements

### Requirement: Campo pendente impede a geração
O valor `PENDENTE` num campo da fonte, e a linha `PENDENTE` num campo de `[prosa]`,
SHALL marcar o que ainda não foi apurado. A fonte com marca pendente MUST reprovar a leitura
da base com PROTOCOLO_ILEGIVEL. A reprovação SHALL listar de uma vez todas as marcas, com
tabela e campo, e linha quando o campo é de `[prosa]`. `busca gerar` MUST NOT gravar o procedimento
dessa base.

#### Scenario: Fonte recém-iniciada
- **WHEN** a fonte da base `lisa` foi criada por `busca iniciar lisa` e ainda não foi
  preenchida
- **THEN** `busca gerar lisa` reprova, listando todos os campos `PENDENTE`, e não
  grava
