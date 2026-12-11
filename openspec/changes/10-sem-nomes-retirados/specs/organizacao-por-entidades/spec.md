## REMOVED Requirements

### Requirement: Chaves retiradas pela organização por entidade
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; a chave ou seção fora do esquema reprova com CONFIGURACAO como desconhecida.

### Requirement: Registro central das execuções retirado
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; o registro das execuções fica nas pastas das bases (`registro-das-execucoes`), `[execucao] registro` reprova como chave desconhecida, e um arquivo deixado sob `[execucao] pasta` reprova `dados validar` como arquivo fora das chaves.
