## ADDED Requirements

### Requirement: Termo excluído fora da consulta e da padronização
`termos validar`, `termos padronizar` e `termos buscar` MUST NOT consultar instrumento, propor
padronização, sugerir termo em outro idioma, apontar duplicata nem pedir aceite para termo da
seção `[excluidos]`. O único efeito desses comandos sobre o termo excluído SHALL ser a
sincronização da sua tabela no arquivo de termos (`gestao-dos-termos`). A listagem SHALL
mostrar os termos excluídos à parte, por idioma, sem estado de consulta.

#### Scenario: Validação com termo excluído
- **WHEN** `[excluidos]` traz `crianza del niño`, em `es`, e se executa `termos validar`
- **THEN** nenhuma requisição se faz para o termo, e ele aparece só na seção de excluídos da
  listagem

#### Scenario: Padronização ignora o excluído
- **WHEN** `[excluidos]` traz `Parenting`, com maiúscula, e se executa `termos padronizar`
- **THEN** o comando não propõe padronização para o termo; a caixa alta reprova na leitura do
  controle terminológico
