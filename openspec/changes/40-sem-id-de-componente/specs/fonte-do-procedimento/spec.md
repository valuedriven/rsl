## MODIFIED Requirements

### Requirement: Critérios declarados com destino
Cada linha de `[[criterios]]` SHALL ter:
- `ids`, uma lista de `CEn`;
- `rotulo`;
- `destino`, que é `consulta`, `ancora`, `interface`, `local`, `variante`, `aproximado`,
  `dispensado` ou `nao`;
- `como`.

O destino `consulta` e o destino `variante` SHALL ter `clausula`, que é a sintaxe literal do
filtro, sem conector na borda: o `AND` que a liga ao bloco é posto pela composição. A
`clausula` de destino `consulta` é a única fonte dos filtros dos blocos de expressão.

O destino `local` SHALL valer só para critério da dimensão do recorte temporal do protocolo
(`[conferencia] dimensao_recorte`): o recorte se aplica pelo ano do registro exportado, e o
procedimento gerado o apresenta como aplicado localmente.

#### Scenario: Filtro sem cláusula
- **WHEN** o critério de recorte temporal da WoS tem `destino = "consulta"` sem `clausula`
- **THEN** a leitura da WoS reprova, nomeando o id desse critério e `clausula`

#### Scenario: Cláusula com conector na borda
- **WHEN** a `clausula` de um critério começa ou termina com `AND`, `OR` ou `NOT`
- **THEN** a leitura da base reprova, nomeando o critério e `clausula`

#### Scenario: Recorte local declarado
- **WHEN** a fonte da ERIC declara os dois critérios de recorte temporal com `destino = "local"`
- **THEN** a leitura aceita, e a §2 do procedimento gerado diz que o critério se aplica
  localmente, pelo ano do registro exportado

#### Scenario: Recorte local fora do intervalo temporal
- **WHEN** a fonte de uma base declara o critério de idioma com `destino = "local"`
- **THEN** a leitura da base reprova, nomeando o critério e dizendo que `local` vale só para
  o critério de intervalo temporal

### Requirement: Degrau e disparo coerentes com a escada
O `degrau` SHALL ser da escada do protocolo e da classe da variante; mais de uma variante no
mesmo degrau é admitida, e o `NOT` é admitido como qualquer degrau. O `disparo` SHALL ser da
classe: `recusa_interface` ou `teto_retorno` em `contingencia`; `recuperacao_sementes` ou
`anatomia_da_perda` em `revocacao`; `volume` em `precisao`; `medicao` em `medicao`. Violação
MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a variante e os valores admitidos.

#### Scenario: Degrau inexistente
- **WHEN** uma variante da Scopus declara `classe = "precisao"` e um degrau que a escada de
  precisão não admite
- **THEN** a leitura da Scopus reprova, nomeando a variante, o degrau e os degraus admitidos

#### Scenario: Disparo incoerente com a classe
- **WHEN** uma variante declara `classe = "precisao"` e `disparo = "recuperacao_sementes"`
- **THEN** a leitura reprova, nomeando a variante e os disparos admitidos para a classe

#### Scenario: Duas variantes no mesmo degrau
- **WHEN** a ERIC declara duas variantes de classe `revocacao` no mesmo degrau, com títulos
  distintos
- **THEN** a leitura aceita

### Requirement: Semente citada pelo DOI na fonte
Cada `[[sementes]]` do `estrategia.toml` SHALL trazer `doi` e `observacao`, e não `id`, e o
procedimento gerado SHALL mostrar a observação na linha da semente de mesmo DOI, com o `id`
vigente.

#### Scenario: Semente renumerada
- **WHEN** a fonte da WoS traz a observação do DOI `10.5771/9783956507762-484`, e o arquivo
  de sementes passa esse DOI de uma semente posterior para uma anterior
- **THEN** o procedimento regenerado da WoS mostra a observação na linha da semente anterior, e nenhuma
  outra linha a mostra

### Requirement: Semente citada pelo DOI na prosa
A prosa da fonte SHALL citar semente por `{semente:DOI}`, que a geração troca pelo `id`
vigente. Marcador com DOI fora do arquivo de sementes, ou de semente sem a base em `bases`,
e identificador de semente escrito por extenso (`SE` seguido de número) MUST reprovar a base
com PROTOCOLO_ILEGIVEL, nomeando o campo de prosa e o trecho.

#### Scenario: Marcador resolvido
- **WHEN** `notas_sementes` da BRAPCI traz `{semente:10.5433/1981-8920.2018v23n1p271}` e o
  DOI é de uma semente da base
- **THEN** o procedimento da BRAPCI traz o id vigente dessa semente no lugar do marcador

#### Scenario: Id por extenso
- **WHEN** `notas_sementes` da WoS traz o identificador de uma semente escrito por extenso
  (`SE` seguido de número)
- **THEN** a leitura da WoS reprova, nomeando `notas_sementes` e o identificador escrito por
  extenso

### Requirement: Autoteste prova a citação pelo DOI
O autoteste SHALL, numa cópia, renumerar as sementes e exigir que o procedimento gerado leve
cada observação e cada marcador ao `id` novo; e SHALL injetar cada defeito da citação (tabela
com `id`, DOI ausente, DOI de outra base, DOI repetido, `SEn` na prosa, marcador com DOI
ausente) e exigir PROTOCOLO_ILEGIVEL.

#### Scenario: Defeito injetado
- **WHEN** o autoteste injeta o identificador de uma semente escrito por extenso em `notas_sementes` de uma cópia da fonte
- **THEN** a leitura da cópia reprova com PROTOCOLO_ILEGIVEL

### Requirement: Fonte localizada pela sigla da base
A fonte do procedimento de cada base SHALL ser o conjunto dos três arquivos editáveis da
pasta da base (`pasta-de-busca-por-base`): `adaptador.toml`, `sondagens.toml` e
`estrategia.toml`, localizados pela sigla no padrão `[execucao] buscas` do `config.toml`. A
prosa da fonte fica nos próprios arquivos, na tabela `[prosa]` de cada um. Arquivo
inexistente MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a base e o caminho procurado.

#### Scenario: Fonte ausente
- **WHEN** a tabela de bases do protocolo traz `eric` e não existe
  o `adaptador.toml` da pasta `eric` de `[execucao] buscas`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o id da base, `eric` e o caminho

#### Scenario: Padrão sem a sigla
- **WHEN** `[execucao] buscas` não contém `{sigla}`
- **THEN** o comando termina com CONFIGURACAO, nomeando a chave

#### Scenario: Arquivo avulso fora da pasta da base
- **WHEN** existem a pasta `wos` de `[execucao] buscas` e um arquivo avulso com o nome da base
  fora dela
- **THEN** a leitura da WoS usa só a pasta, e a configuração não tem chave que aponte o
  arquivo avulso
