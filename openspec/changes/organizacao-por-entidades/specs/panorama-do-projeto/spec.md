## MODIFIED Requirements

### Requirement: Degradação graciosa
Artefato ausente ou ilegível SHALL ser relatado como `ausente`/`ilegível`, com a consequência,
e MUST NOT interromper a visão geral. Só `config.toml` inválido e protocolo ilegível — que
impedem a leitura do projeto — MAY terminar com o código correspondente. O comando SHALL
imprimir a visão inteira e terminar com o código mais grave das verificações que executou:
incoerência de documento ou dado é REPROVADO; ausência de artefato não é falha.

#### Scenario: Exportação ausente
- **WHEN** uma execução está registrada e a exportação correspondente não está no cache
- **THEN** a linha da execução sai como `cache ausente` e a visão geral continua

#### Scenario: Rubrica ausente
- **WHEN** o arquivo de `[gestao] avaliacao` não existe
- **THEN** a avaliação por rubrica sai como `não configurada` e a visão geral continua

#### Scenario: Configuração inválida
- **WHEN** `config.toml` está inválido
- **THEN** o comando termina com CONFIGURACAO, e nenhuma outra saída é produzida

### Requirement: Pendências dos artefatos e pendências registradas
O panorama SHALL distinguir as pendências dos artefatos, derivadas por `pendencias mostrar`,
das pendências registradas no arquivo de `[gestao] pendencias`, e MUST NOT gravar nenhuma das duas.
Cada lista MUST ser apresentada com a sua origem; as registradas MUST ser identificadas pelo
`PDnn`.

#### Scenario: Duas listas
- **WHEN** há pendências de artefato e pendências registradas
- **THEN** a saída mostra as duas listas separadas, com os `PDnn` das registradas

#### Scenario: Backlog intacto
- **WHEN** o panorama é executado
- **THEN** o arquivo de `[gestao] pendencias` permanece inalterado

### Requirement: Nenhum artefato fica invisível
A lista de artefatos SHALL ser derivada das chaves de `[protocolo]`, `[gestao]` (e `[gestao.plano]`), `[execucao]`,
`[temporarios]` e `[saidas]`, com os templates expandidos. Chave nova MUST aparecer no panorama ou ser
declarada como não exibida, com a razão. O autoteste MUST acrescentar uma chave e exigir que o
panorama a relacione ou reprove.

#### Scenario: Chave nova
- **WHEN** uma chave nova entra em `[protocolo]` e o panorama não a exibe
- **THEN** o autoteste reprova, e o pesquisador a inclui ou declara a razão de não exibir

#### Scenario: Template expandido
- **WHEN** `[execucao] buscas` traz `{sigla}`
- **THEN** o panorama lista, por base da tabela do protocolo, os quatro arquivos da pasta
  da base
