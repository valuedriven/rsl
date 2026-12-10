# Spec Delta

## ADDED Requirements

### Requirement: Registro central das execuções retirado
O registro das execuções SHALL ficar só nas pastas das bases. `[execucao] registro` na
configuração MUST reprovar com CONFIGURACAO, nomeando o `execucoes.toml` da pasta da base, e
um registro central deixado sob `[execucao] pasta` MUST reprovar `dados validar` como arquivo
fora das chaves.

#### Scenario: Chave antiga
- **WHEN** o `config.toml` traz `[execucao] registro`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando o
  `execucoes.toml` da pasta da base

#### Scenario: Registro central esquecido
- **WHEN** o `registro_coleta.toml` continua na pasta `auditoria_corpus` de `[execucao] pasta`
  e a configuração não tem chave para ele
- **THEN** `dados validar` reprova, nomeando o arquivo e `[execucao]`
