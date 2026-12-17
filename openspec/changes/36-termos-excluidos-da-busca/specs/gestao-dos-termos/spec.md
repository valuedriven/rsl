## ADDED Requirements

### Requirement: Seção de termos excluídos no controle terminológico
O controle terminológico SHALL admitir a seção única `[excluidos]`, fora de `[[quadros]]`,
com uma lista por idioma do quadro (`pt`, `en`, `es`). A seção é opcional, e cada lista
também. O termo excluído SHALL seguir a forma dos demais termos do quadro: sem flexão, em
caixa baixa e uma única vez por idioma. Idioma fora dos do quadro, chave desconhecida, termo
repetido no mesmo idioma ou termo que também conste de uma linha de qualquer faceta no mesmo
idioma MUST reprovar a leitura com PROTOCOLO_ILEGIVEL, nomeando a seção, o idioma e o termo.
O esquema SHALL constar de `projeto mostrar --gramatica`.

#### Scenario: Seção ausente
- **WHEN** o controle terminológico não traz `[excluidos]`
- **THEN** a leitura aceita o arquivo, e não há termo excluído

#### Scenario: Termo excluído e incluído ao mesmo tempo
- **WHEN** `[excluidos]` traz `ontology` em `en`, e `ontology` está nos descritores do QT1 em `en`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando `[excluidos]`, `en`, `ontology`
  e a faceta em que o termo também consta

#### Scenario: Idioma fora do quadro
- **WHEN** `[excluidos]` traz a lista `fr`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando `[excluidos]` e `fr`

### Requirement: Termo excluído no arquivo de termos
O arquivo de termos SHALL ter uma tabela `[[termos]]` por termo excluído, identificada por
`faceta = "excluidos"`, `idioma` e `termo`, e sincronizada com a seção `[excluidos]` como as
dos demais termos. Nessa tabela, SHALL valer só os campos de contagem (`contagem`, `formas` e
`origem`) e `nota_escopo`. Campo da consulta, `termo_adotado`, `aceite_ReT`,
`recusa_padronizacao` ou `equivale` MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a tabela e
o campo.

#### Scenario: Termo excluído acrescentado
- **WHEN** o pesquisador inclui `child rearing` em `[excluidos]`, em `en`
- **THEN** `termos validar --gravar` cria a tabela com `faceta = "excluidos"`, `idioma` e
  `termo`, sem campo de consulta, e `protocolo validar --termos` reprova antes da gravação,
  nomeando a tabela que falta

#### Scenario: Plural irregular do termo excluído
- **WHEN** a tabela de `child` em `[excluidos]` (en) declara `contagem = "irregular"`,
  `formas = ["children"]` e `origem`
- **THEN** a leitura aceita a tabela, e a flexão do termo produz `children`

#### Scenario: Consulta em termo excluído
- **WHEN** a tabela de um termo excluído traz `termo_recomendado`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e `termo_recomendado`
