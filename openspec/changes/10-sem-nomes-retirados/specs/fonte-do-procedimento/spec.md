## ADDED Requirements

### Requirement: Fonte localizada pela sigla da base
A fonte do procedimento de cada base SHALL ser o conjunto dos três arquivos editáveis da
pasta da base (`pasta-de-busca-por-base`): `adaptador.toml`, `sondagens.toml` e
`estrategia.toml`, localizados pela sigla no padrão `[execucao] buscas` do `config.toml`. A
prosa da fonte fica nos próprios arquivos, na tabela `[prosa]` de cada um. Arquivo
inexistente MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a base e o caminho procurado.

#### Scenario: Fonte ausente
- **WHEN** a tabela de bases do protocolo traz `eric` e não existe
  o `adaptador.toml` da pasta `eric` de `[execucao] buscas`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando BD3, `eric` e o caminho

#### Scenario: Padrão sem a sigla
- **WHEN** `[execucao] buscas` não contém `{sigla}`
- **THEN** o comando termina com CONFIGURACAO, nomeando a chave

#### Scenario: Arquivo avulso fora da pasta da base
- **WHEN** existem a pasta `wos` de `[execucao] buscas` e um arquivo avulso com o nome da base
  fora dela
- **THEN** a leitura da WoS usa só a pasta, e a configuração não tem chave que aponte o
  arquivo avulso

### Requirement: Fragmentos de prosa com nome do conjunto
A tabela `[prosa]` da fonte SHALL admitir só os campos de texto que a gramática declara,
cada um em markdown, em texto de várias linhas:
- `notas_sintaxe`;
- `estrategia_de_proximidade`;
- `como_executar`, obrigatório;
- `notas_execucao`;
- `notas_sementes`.

Campo de nome desconhecido em `[prosa]`, ou a falta de `como_executar`, MUST reprovar a base
com PROTOCOLO_ILEGIVEL, nomeando o campo e os nomes admitidos.

#### Scenario: Fragmento com nome errado
- **WHEN** a fonte da BRAPCI traz `[prosa] variante`
- **THEN** a leitura da BRAPCI reprova, nomeando o campo e os nomes admitidos

#### Scenario: Campo de prosa fora do conjunto
- **WHEN** a fonte da WoS traz, em `[prosa]`, campo fora do conjunto
- **THEN** a leitura da WoS reprova o campo como desconhecido, nomeando a base e o campo

### Requirement: DOI da fonte casado com as sementes
O `doi` de cada `[[sementes]]` da fonte SHALL casar, em caixa baixa e sem prefixo de URL, com
uma semente cuja lista `bases` contém a sigla da base. DOI ausente do arquivo
de sementes, DOI de semente sem a base e DOI repetido na fonte MUST reprovar a base com
PROTOCOLO_ILEGIVEL, nomeando o DOI.

#### Scenario: DOI fora do arquivo de sementes
- **WHEN** a fonte da ERIC traz a observação de um DOI que saiu do arquivo de sementes
- **THEN** a leitura da ERIC reprova, nomeando o DOI

#### Scenario: Campo de semente fora do conjunto
- **WHEN** um `[[sementes]]` da fonte traz campo fora do conjunto
- **THEN** a leitura da base reprova o campo como desconhecido, nomeando a base e o campo

## REMOVED Requirements

### Requirement: Fonte localizada pela sigla
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Fonte localizada pela sigla da base», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Fragmentos de prosa com nome fixo
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Fragmentos de prosa com nome do conjunto», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: DOI da fonte casado com o arquivo de sementes
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «DOI da fonte casado com as sementes», com o texto vigente e as recusas como casos da recusa genérica.
