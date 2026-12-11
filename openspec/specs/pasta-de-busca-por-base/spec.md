# pasta-de-busca-por-base Specification

## Purpose

Organizar o que se sabe e o que se decide sobre cada base numa pasta própria, com um arquivo
por natureza de conteúdo — o que a base faz, como se verifica, o que se decide e o
procedimento gerado —, de modo que cada arquivo tenha um só autor e uma só finalidade.

## Requirements

### Requirement: Pasta da base localizada pela sigla
A pasta de cada base SHALL ser localizada pela sigla da tabela de bases do protocolo, no
padrão `[execucao] buscas` do `config.toml`, que MUST conter `{sigla}`. No projeto, a
pasta de cada base fica em `[execucao] pasta`. Padrão sem `{sigla}` MUST terminar com CONFIGURACAO, nomeando a
chave. Pasta ausente MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a base e o caminho.

#### Scenario: Pasta da WoS
- **WHEN** a configuração é a do projeto e a tabela de bases traz `wos`
- **THEN** a pasta da WoS é a pasta `wos` de `[execucao] buscas`

#### Scenario: Padrão sem a sigla
- **WHEN** `[execucao] buscas = "buscas"`
- **THEN** o comando termina com CONFIGURACAO, nomeando `[execucao] buscas`

#### Scenario: Pasta ausente
- **WHEN** a tabela de bases traz `eric` e a pasta `eric` de `[execucao] buscas` não existe
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando BD3, `eric` e o caminho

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
- **WHEN** se executa `projeto mostrar --gramatica`
- **THEN** o contrato nomeia os cinco arquivos da pasta da base e a natureza de cada um

### Requirement: Natureza de cada arquivo
Cada tabela da fonte SHALL pertencer a um único arquivo da pasta, como a gramática declara.
`adaptador.toml` guarda o que a base faz; `sondagens.toml`, os roteiros e os resultados
registrados; `estrategia.toml`, o que se decide fazer na base; `execucoes.toml`, as execuções
registradas. Tabela no arquivo errado MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a
tabela e o arquivo onde ela pertence.

#### Scenario: Distribuição das tabelas
- **WHEN** se executa `projeto mostrar --gramatica`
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
`buscas validar` MUST reprovar a base cuja pasta contém arquivo ou subpasta diferente
dos arquivos de nome fixo, nomeando o caminho. Nenhum subcomando SHALL gravar na pasta da base
arquivo que não seja um deles.

#### Scenario: Cópia esquecida na pasta
- **WHEN** existe o `estrategia_antiga.toml` da pasta `wos` de `[execucao] buscas`
- **THEN** `buscas validar` reprova a WoS, nomeando o arquivo

#### Scenario: Pasta de tipo ao lado das pastas de base
- **WHEN** existe o `adaptador_wos.toml` da pasta `adaptadores` de `[execucao] buscas`, e `adaptadores` não é sigla da
  tabela de bases
- **THEN** `projeto validar --configuracao` reprova, nomeando a pasta que não corresponde a base do
  protocolo

#### Scenario: Conferência desligada
- **WHEN** a reprovação de arquivo estranho na pasta é desligada no autoteste
- **THEN** o caso da cópia esquecida falha

### Requirement: Início da pasta de uma base nova
`python3 -m rsl buscas iniciar --base <base>` SHALL criar, de forma atômica, a pasta da base
com os três arquivos editáveis. O derivável do protocolo, do quadro e do arquivo de sementes
vem preenchido; o que exige apuração ou decisão vem `PENDENTE`. O comando MUST NOT criar
`procedimento.md`.

#### Scenario: O que vem em cada arquivo
- **WHEN** se executa `buscas iniciar --base lisa` para base registrada no protocolo
- **THEN** `adaptador.toml` traz um elemento de `[[sintaxe]]` por categoria mínima, com
  `sondagem = "PENDENTE"`, e as capacidades de `[adaptador]` com o elemento `PENDENTE`;
  `sondagens.toml` vem sem sondagem e sem bloco de resultados;
  `estrategia.toml` traz uma linha de `[[criterios]]` por critério do protocolo, os idiomas
  do quadro por faceta, `plural = "explícito"` e uma linha de `[[sementes]]` por semente com
  `lisa` em `bases`

#### Scenario: Pasta já existente
- **WHEN** se executa `buscas iniciar --base wos` e a pasta `wos` de `[execucao] buscas` existe
- **THEN** o comando nada grava, sai com USO e nomeia a pasta existente

#### Scenario: Base fora do protocolo
- **WHEN** se executa `buscas iniciar --base lisa` e o protocolo não tem a sigla `lisa`
- **THEN** o comando nada grava, sai com USO e diz que a base precisa primeiro ser
  registrada no protocolo

### Requirement: Autoteste prova a pasta
O autoteste SHALL provar, numa cópia, a localização pela sigla, o padrão sem `{sigla}`, a
pasta ausente, o arquivo editável ausente, a tabela no arquivo errado, a pasta fechada e o
início da pasta, e cada caso MUST falhar com a validação correspondente desligada.

#### Scenario: Casos cobertos
- **WHEN** se executa `projeto validar --autoteste`
- **THEN** há caso para cada validação desta capacidade, e todos passam

#### Scenario: Validação de arquivo errado desligada
- **WHEN** a reprovação da tabela no arquivo errado é desligada
- **THEN** o caso do critério no adaptador falha
