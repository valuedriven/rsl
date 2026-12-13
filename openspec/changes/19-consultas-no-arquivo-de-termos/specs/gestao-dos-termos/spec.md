## MODIFIED Requirements

### Requirement: Arquivo de termos
O arquivo de termos, localizado por `[protocolo] termos`, SHALL ser um TOML escrito pelo
pesquisador e pelo script, com uma tabela `[[termos]]` por termo do quadro, identificada por `faceta`,
`idioma` e `termo`. Os campos opcionais SHALL ser os da consulta (`consultado_em`,
`origem_da_consulta`, `termos_localizados`, `termo_recomendado`, `recomendacao`, escritos pelo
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

### Requirement: Arquivo de termos sincronizado com o quadro
O arquivo de termos SHALL ter exatamente uma tabela `[[termos]]` por termo do quadro
corrente. `termos validar --gravar` SHALL criá-la para o termo novo, só com a identificação e o que a
consulta da mesma execução trouxer, e retirar a do termo que saiu do quadro, com os seus campos
e sem histórico. Nas tabelas que permanecem, o script SHALL alterar só as linhas dos campos da
consulta e acrescentar, quando ausentes, `termo_adotado = ""` ao termo consultado e
`aceite_ReT = ""` ao termo que aguarda aceite; os campos do
pesquisador, os comentários e `[[palavras]]` SHALL ficar byte a byte. `[[palavras]]` não é
sincronizada. `protocolo validar --termos` MUST reprovar o arquivo de termos dessincronizado,
nomeando os termos que faltam e os que sobram, e orientar `termos validar --gravar`.

#### Scenario: Termo retirado do quadro
- **WHEN** o pesquisador retira `educação digital` do CT2 em pt, e o termo declara
  `contagem = "nao_contavel"`
- **THEN** `termos validar --gravar` retira a tabela do termo, com a contagem, e a lista na
  saída

#### Scenario: Termo acrescentado
- **WHEN** o pesquisador inclui `learning design` na FCT3 em en
- **THEN** `termos validar --gravar` cria a tabela com `faceta`, `idioma` e `termo`, sem campos
  da consulta enquanto o termo aguarda consulta

#### Scenario: Dessincronizado
- **WHEN** o quadro foi editado e o arquivo de termos não foi regravado
- **THEN** `protocolo validar --termos` reprova, nomeando cada termo que falta e cada tabela que
  sobra
