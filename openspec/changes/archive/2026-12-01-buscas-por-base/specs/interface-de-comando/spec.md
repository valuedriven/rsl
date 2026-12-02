# Spec Delta

## ADDED Requirements

### Requirement: Chaves retiradas pela pasta por base
As chaves `[documentos] procedimento`, `[documentos] procedimento_fonte` e
`[dados] sondagens` MUST reprovar a configuração com CONFIGURACAO. A mensagem das duas
primeiras MUST nomear `[documentos] buscas`; a da terceira MUST dizer que o resultado de
sondagem fica no `sondagens.toml` da pasta da base.

#### Scenario: Fonte na chave antiga
- **WHEN** o `config.toml` traz `[documentos] procedimento_fonte`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem
  nomeia a chave antiga e `[documentos] buscas`

#### Scenario: Arquivo de sondagens na configuração
- **WHEN** o `config.toml` traz `[dados] sondagens`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem diz
  onde fica o resultado de sondagem

#### Scenario: Recusa desligada
- **WHEN** a recusa de `[dados] sondagens` é desligada no autoteste
- **THEN** o caso do arquivo de sondagens na configuração falha
