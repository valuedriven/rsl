# Delta: gestao-dos-termos

## MODIFIED Requirements

### Requirement: Arquivo de termos
O arquivo de termos, localizado por `[protocolo] termos`, SHALL ser um TOML escrito pelo
pesquisador e pelo script, com uma tabela `[[termos]]` por termo do quadro, identificada por `faceta`,
`idioma` e `termo`. Os campos opcionais SHALL ser os da consulta (`consultado_em`,
`origem_da_consulta`, `termos_localizados`, `termo_recomendado`, `classificacao_recomendada`, escritos pelo
script) e os do pesquisador: `recusa_padronizacao`, `termo_adotado`, `aceite_ReT`, `contagem`, `formas`, `origem`, `equivale` e `nota_escopo`. `contagem` SHALL
admitir `nao_contavel`, `irregular` e `vetada`; `irregular` e `vetada` exigem `formas`, e
`nao_contavel` não as admite. Toda `contagem` SHALL ter `origem`. Campo desconhecido,
identificação ausente, chave repetida ou `contagem` incoerente com `formas` MUST reprovar com
PROTOCOLO_ILEGIVEL, nomeando a tabela e o campo. O esquema SHALL constar de
`projeto mostrar --gramatica`.

#### Scenario: Termo com decisão e contagem
- **WHEN** `pedagogical content knowledge` (FCT2, en) tem `aceite_ReT = true`,
  `contagem = "nao_contavel"` e `origem`
- **THEN** a leitura aceita a tabela, e o termo entra no bloco sem plural

#### Scenario: Contagem sem origem
- **WHEN** uma tabela traz `contagem = "irregular"` e `formas`, sem `origem`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e `origem`

#### Scenario: Campo do script no arquivo de termos
- **WHEN** uma tabela traz `consultado_em`, `origem_da_consulta` e `termos_localizados`
- **THEN** a leitura aceita a tabela, e os campos valem como a consulta do termo

