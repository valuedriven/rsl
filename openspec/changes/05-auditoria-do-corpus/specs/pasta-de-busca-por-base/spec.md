# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: Quatro arquivos de nome fixo`
- TO: `### Requirement: Arquivos de nome fixo`

## MODIFIED Requirements

### Requirement: Arquivos de nome fixo
A pasta da base SHALL conter `adaptador.toml`, `sondagens.toml` e `estrategia.toml`, que se
editam, e `procedimento.md`, saída de geração; e, depois da primeira execução importada,
`execucoes.toml`, escrito só pelo fluxo de execução. Os nomes são forma, declarados uma vez na
gramática. A falta de um arquivo editável MUST reprovar a base com PROTOCOLO_ILEGIVEL,
nomeando o arquivo; a falta de `execucoes.toml` MUST NOT reprovar.

#### Scenario: Arquivo editável ausente
- **WHEN** a pasta `scopus` de `[execucao] buscas` não tem `estrategia.toml`
- **THEN** a leitura da Scopus reprova, nomeando o `estrategia.toml` da pasta `scopus` de `[execucao] buscas`; as demais
  bases não são afetadas

#### Scenario: Nomes na gramática
- **WHEN** se executa `gramatica mostrar`
- **THEN** o contrato nomeia os cinco arquivos da pasta da base e a natureza de cada um

### Requirement: Natureza de cada arquivo
Cada tabela da fonte SHALL pertencer a um único arquivo da pasta, como a gramática declara.
`adaptador.toml` guarda o que a base faz; `sondagens.toml`, os roteiros e os resultados
registrados; `estrategia.toml`, o que se decide fazer na base; `execucoes.toml`, as execuções
registradas. Tabela no arquivo errado MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a
tabela e o arquivo onde ela pertence.

#### Scenario: Distribuição das tabelas
- **WHEN** se executa `gramatica mostrar`
- **THEN** `adaptador.toml` traz `[[sintaxe]]`, `[[regras_de_montagem]]`, `[adaptador]` e
  `[prosa] notas_sintaxe`; `sondagens.toml` traz `[[sondagens]]` e o bloco de resultados;
  `estrategia.toml` traz `[[criterios]]`, `[cobertura]`, `[[reducao]]`, `[composicao]`,
  `[[consultas_de_campo]]`, `[[subconjuntos]]`, `[[radical]]`, `[execucao]`,
  `[[curadas]]`, `[[sementes]]`, `ressalvas` e os demais campos de `[prosa]`;
  `execucoes.toml` traz `[[execucoes]]`

#### Scenario: Critério no adaptador
- **WHEN** o `adaptador.toml` da pasta `wos` de `[execucao] buscas` traz `[[criterios]]`
- **THEN** a leitura da WoS reprova, nomeando `[[criterios]]` e `estrategia.toml`

### Requirement: Pasta da base fechada
`documentos validar` MUST reprovar a base cuja pasta contém arquivo ou subpasta diferente
dos arquivos de nome fixo, nomeando o caminho. Nenhum subcomando SHALL gravar na pasta da base
arquivo que não seja um deles.

#### Scenario: Cópia esquecida na pasta
- **WHEN** existe o `estrategia_antiga.toml` da pasta `wos` de `[execucao] buscas`
- **THEN** `documentos validar` reprova a WoS, nomeando o arquivo

#### Scenario: Pasta de tipo ao lado das pastas de base
- **WHEN** existe o `adaptador_wos.toml` da pasta `adaptadores` de `[execucao] buscas`, e `adaptadores` não é sigla da
  tabela de bases
- **THEN** `documentos validar` reprova, nomeando a pasta que não corresponde a base do
  protocolo

#### Scenario: Conferência desligada
- **WHEN** a reprovação de arquivo estranho na pasta é desligada no autoteste
- **THEN** o caso da cópia esquecida falha
