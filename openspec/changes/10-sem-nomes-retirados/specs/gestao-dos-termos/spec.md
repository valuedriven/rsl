## MODIFIED Requirements

### Requirement: Autoteste prova a gestão dos termos
O autoteste SHALL provar: a leitura e a reprovação do esquema; a precedência termo, palavra e
regra, nos três idiomas; a sincronização com o quadro, com a preservação byte a byte; a
sincronia das listas, com acréscimo só à forma radical; a reprovação da seleção defasada, da
forma solta e da equivalência inválida.

#### Scenario: Conferência desligada
- **WHEN** o autoteste desliga a conferência da forma solta
- **THEN** o caso da forma solta passa, e o autoteste prova que, com a conferência, a base
  reprova

## REMOVED Requirements

### Requirement: Migração única dos arquivos de termos
**Reason**: vale o estado atual; o histórico fica no git.
**Migration**: nenhuma; a migração foi feita, e os arquivos de destino são os vigentes.
