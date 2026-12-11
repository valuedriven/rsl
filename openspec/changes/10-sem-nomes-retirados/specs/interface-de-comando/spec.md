## ADDED Requirements

### Requirement: Ponto de entrada único dos comandos
Toda operação SHALL ser executada por `python3 -m rsl <subcomando>`, a partir da raiz do
projeto. Os subcomandos canônicos SHALL ser os de “Comandos canônicos por entidade”, na forma
`<componente> <verbo> [opções]`, e a ajuda do topo SHALL agrupá-los pela entidade do
componente.

#### Scenario: Ajuda
- **WHEN** se executa `python3 -m rsl` sem subcomando
- **THEN** a ajuda lista os componentes canônicos agrupados por entidade, inclusive `buscas`,
  `corpus` e `projeto`, e a saída tem o código USO

#### Scenario: Ajuda do subcomando de geração
- **WHEN** se executa `python3 -m rsl expressoes gerar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado

#### Scenario: Ajuda da geração dos procedimentos
- **WHEN** se executa `python3 -m rsl buscas gerar -h`
- **THEN** a ajuda mostra a base opcional e a opção `--gravar`. Diz também que, sem a
  base, o comando age sobre todas as bases, que, sem `--gravar`, nada é gravado, e que o
  procedimento é saída e se edita pela fonte

#### Scenario: Ajuda do início da fonte
- **WHEN** se executa `python3 -m rsl buscas iniciar -h`
- **THEN** a ajuda diz que o comando cria a fonte de uma base já registrada no protocolo, com
  os campos não deriváveis marcados `PENDENTE`, e que não sobrescreve fonte existente

#### Scenario: Ajuda do registro da execução
- **WHEN** se executa `python3 -m rsl buscas importar -h`
- **THEN** a ajuda mostra `--retorno`, `--data-hora` e `--filtro`, e diz que a execução é
  importada para a coleção do Zotero

#### Scenario: Ajuda da reobtenção da exportação
- **WHEN** se executa `python3 -m rsl buscas obter -h`
- **THEN** a ajuda diz que a exportação é reobtida da coleção da execução e gravada no cache

#### Scenario: Ajuda da deduplicação
- **WHEN** se executa `python3 -m rsl corpus deduplicar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é movido nem gravado

#### Scenario: Ajuda das ações da derivação
- **WHEN** se executa `python3 -m rsl expressoes contar -h`, `python3 -m rsl corpus derivar -h`
  ou `python3 -m rsl corpus filtrar -h`
- **THEN** a ajuda nomeia o arquivo que a ação grava e remete às outras duas

#### Scenario: Script fora do pacote não é ponto de entrada
- **WHEN** se procura script de comando diretamente em `src/`, fora do pacote `rsl`
- **THEN** nenhum existe, e nenhum documento do projeto cita script de `src/` como comando

#### Scenario: Sincronização só lê arquivo de chave da configuração
- **WHEN** se executa `python3 -m rsl sementes sincronizar`
- **THEN** o comando só lê e grava arquivo que seja chave da configuração, e nenhum documento
  do projeto cita como comando a reconciliação de arquivo fora delas

#### Scenario: Ajuda da sincronização das sementes
- **WHEN** se executa `python3 -m rsl sementes sincronizar -h`
- **THEN** a ajuda mostra as opções `--gravar` e `--arquivo`, diz que o arquivo de sementes
  comanda a coleção e que, sem `--gravar`, nada é gravado no Zotero nem na cópia, e nomeia as
  etapas encadeadas

#### Scenario: Catálogo no ponto de entrada
- **WHEN** se executa `python3 -m rsl projeto gerar --catalogo -h`
- **THEN** a ajuda descreve a geração do catálogo e a saída não tem código de erro

#### Scenario: Comando canônico agrupado
- **WHEN** se executa `python3 -m rsl indicadores medir --recuperacao`
- **THEN** a operação mede a recuperação das sementes

#### Scenario: Ensaio seco sem planilha
- **WHEN** se executa `python3 -m rsl termos ensaiar`
- **THEN** o ensaio seco é impresso e nenhum arquivo é gravado

#### Scenario: Subcomando fora da lista de sementes
- **WHEN** se executa `python3 -m rsl sementes inexistente`
- **THEN** a saída tem o código USO, nada é consultado nem gravado, e nenhum documento do
  projeto cita o subcomando como comando

#### Scenario: Ajuda da avaliação
- **WHEN** se executa `python3 -m rsl projeto avaliar -h`
- **THEN** a ajuda mostra `--detalhado`, `--json` e `--secao`, e diz que o comando não grava
  arquivo

#### Scenario: Ajuda do panorama
- **WHEN** se executa `python3 -m rsl projeto mostrar -h`
- **THEN** a ajuda mostra `--mapa`, `--etapas`, `--fluxo`, `--json` e `--copia`, e diz que o
  comando não grava arquivo e lê as sementes do Zotero vivo, ou do instantâneo com `--copia`

#### Scenario: Panorama canônico
- **WHEN** se executa `python3 -m rsl projeto mostrar`
- **THEN** a saída traz a etapa, os artefatos, as execuções, as métricas, as pendências e o
  próximo passo, sem exigir outra conferência

#### Scenario: Impacto canônico
- **WHEN** se executa `python3 -m rsl projeto mostrar --dependencias --componente QT3`
- **THEN** a saída lista os dependentes do componente, com a ação de cada aresta

#### Scenario: Cascata canônica
- **WHEN** se executa `python3 -m rsl projeto validar --dependencias`
- **THEN** a saída relata o estado de cada aresta do grafo

#### Scenario: Subcomando fora da lista de termos
- **WHEN** se executa `python3 -m rsl termos inexistente`
- **THEN** a saída tem o código USO, nada é consultado nem gravado, e nenhum documento do
  projeto cita o subcomando como comando

#### Scenario: Ajuda do controle terminológico
- **WHEN** se executa `python3 -m rsl termos validar -h`
- **THEN** a ajuda mostra `--gravar` e `--listar`, não pede base, diz que sem `--gravar`
  nada é gravado e a consulta fica restrita às células pendentes de idioma, e descreve as
  ações do `--gravar` sobre a célula pendente, as duplicatas, a adoção, a substituição, a
  mudança de linha e as STRs

#### Scenario: Ajuda do controle terminológico
- **WHEN** se executa `python3 -m rsl termos -h`
- **THEN** a ajuda lista `validar`, `padronizar`, `buscar` e `sugerir`

#### Scenario: Ajuda da atualização
- **WHEN** se executa `python3 -m rsl projeto atualizar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado, e que só as
  ações `regenerar` com comando declarado são executadas

#### Scenario: Padronização na ajuda
- **WHEN** se executa `python3 -m rsl termos padronizar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado e nenhuma
  requisição é feita

### Requirement: Configuração dos registros de validação
`[execucao] consultas` e `[protocolo] termos` SHALL constar do `config.toml` e apontar o
registro de consultas terminológicas e o arquivo de termos.

#### Scenario: Chaves presentes
- **WHEN** a configuração do projeto é lida
- **THEN** `[execucao] consultas` resolve o registro de consultas, e `[protocolo] termos`, o
  arquivo de termos

#### Scenario: Chave ausente
- **WHEN** o `config.toml` não traz `[protocolo] termos`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, nomeando a
  chave

#### Scenario: Chave desconhecida em [dados]
- **WHEN** o `config.toml` traz, em `[dados]`, chave que o esquema não declara
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia a chave como desconhecida

#### Scenario: Chave desconhecida em [execucao]
- **WHEN** o `config.toml` traz, em `[execucao]`, chave que o esquema não declara
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia a chave como desconhecida

#### Scenario: Seção fora do esquema
- **WHEN** o `config.toml` traz seção que o esquema não declara
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia a seção como desconhecida

#### Scenario: Caminho alterado
- **WHEN** o pesquisador muda `[execucao] consultas`
- **THEN** `termos validar --gravar` grava no caminho novo, e o caminho antigo não é lido

### Requirement: Nome de comando escrito em arquivo
Nome de comando que um leitor interpreta num arquivo do projeto SHALL ser conferido contra a
tabela de comandos: aresta de regeneração de `[gestao] avaliacao` com comando que a tabela
não declara MUST reprovar o grafo. Marcador de bloco gravado em arquivo do projeto MUST NOT
conter nome de comando; o marcador de início dos resultados registrados no `sondagens.toml`
é `# >>> resultados registrados — gerado; não editar`, e arquivo com outro marcador MUST
reprovar com DADOS.

#### Scenario: Aresta com comando fora da tabela
- **WHEN** uma aresta de regeneração de `[gestao] avaliacao` traz `comando = "inexistente gerar"`
- **THEN** a leitura do grafo reprova, nomeando a aresta e o comando

#### Scenario: Marcador diferente do vigente
- **WHEN** um `sondagens.toml` traz marcador diferente do vigente
- **THEN** `buscas sondar` sai com DADOS, sem ler nem gravar resultados

### Requirement: Manifesto de execuções e nova baixa
`--lote MANIFESTO` SHALL ler um arquivo TOML com as entradas do registro individual, conferir
todas antes de gravar e, havendo recusa, MUST NOT gravar nenhuma, listando todas e terminando
com o código mais grave. `--rebaixar` SHALL baixar de novo as cópias de execução que o
comando usa. Opção que o comando não declara MUST terminar com USO.

#### Scenario: Opção desconhecida na nova baixa
- **WHEN** se executa `python3 -m rsl indicadores medir --recuperacao --opcao-alheia`
- **THEN** a saída tem o código USO, nomeando a opção como desconhecida

### Requirement: Leitura do instantâneo por cópia
`--copia` SHALL ler o instantâneo da fonte externa que o comando usa, em vez da fonte viva,
sem acesso à rede; a ajuda de cada comando SHALL nomear a chave do `config.toml` do
instantâneo que ele lê. Opção que o comando não declara MUST terminar com USO.

#### Scenario: Contagens sem o Zotero
- **WHEN** se executa `python3 -m rsl corpus contar --copia`
- **THEN** as contagens vêm do registro das execuções e de `[execucao] instantaneo_prisma`,
  e o Zotero não é acessado

#### Scenario: Opção desconhecida na leitura do instantâneo
- **WHEN** se executa `python3 -m rsl corpus contar --opcao-alheia`
- **THEN** a saída tem o código USO, nomeando a opção como desconhecida

## MODIFIED Requirements

### Requirement: Lista fechada de ações
A ação de todo subcomando SHALL ser um verbo desta lista, com o significado declarado:

| Verbo | Significado |
| --- | --- |
| `mostrar` | exibe estado, contrato ou roteiro, sem julgar |
| `validar` | confere contra regras e reprova; com `--gravar`, aplica as correções que calcula |
| `avaliar` | aplica a rubrica e produz o dossiê, sem reprovar |
| `medir` | calcula métrica sobre dados reais, com o parâmetro do protocolo |
| `ensaiar` | prévia sobre caso mínimo, limite inferior, sem valor de aceite |
| `diagnosticar` | explica a causa de um resultado medido |
| `simular` | calcula o efeito de alteração hipotética sem aplicá-la |
| `gerar` | produz saída derivada de fonte do projeto |
| `derivar` | calcula conjuntos derivados das execuções, sem nova consulta |
| `contar` | calcula contagens a partir das execuções ou do Zotero, sem nova consulta à base |
| `filtrar` | prepara a filtragem dos estudos a partir dos registros derivados |
| `iniciar` | cria estrutura a partir do modelo, sem sobrescrever; com `--gravar`, cria |
| `sondar` | roteiro e registro de sondagem |
| `importar` | traz exportação externa e registra a execução |
| `obter` | recompõe cache a partir da fonte viva |
| `versionar` | calcula a versão ativa por par e lista as execuções; com `--gravar`, materializa o estado |
| `expurgar` | planeja e, com `--gravar`, apaga itens e coleções das versões vencidas |
| `sincronizar` | alinha fonte externa ao arquivo do projeto e refaz a cópia |
| `buscar` | consulta fonte externa e grava o registro |
| `sugerir` | propõe candidatos |
| `padronizar` | aplica ao quadro as propostas de padronização com resposta única; sem `--gravar`, mostra o plano |
| `deduplicar` | planeja e, com `--gravar`, executa a deduplicação |
| `complementar` | preenche campo vazio de registro a partir de fonte externa; sem `--gravar`, mostra o plano |
| `atualizar` | executa em ordem a regeneração do defasado |

Verbo novo exige incluí-lo nesta lista e na tabela de comandos.

#### Scenario: Ação fora da lista reprovada
- **WHEN** a conferência de construção percorre uma tabela de comandos com a ação `apagar`
- **THEN** a conferência reprova, porque `apagar` não está na lista fechada

## REMOVED Requirements

### Requirement: Ponto de entrada único
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Ponto de entrada único dos comandos», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Configuração dos registros da validação
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Configuração dos registros de validação», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Nome de comando gravado em arquivo
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Nome de comando escrito em arquivo», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Correspondência com os nomes das specs
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; as specs citam só os nomes canônicos.

### Requirement: Nomes antigos recusados
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; o nome fora da lista de comandos termina com USO pela recusa do parser. As chaves retiradas reprovam com CONFIGURACAO como desconhecidas.

### Requirement: Chaves retiradas pela reorganização dos arquivos
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; a chave ou seção fora do esquema reprova com CONFIGURACAO como desconhecida.

### Requirement: Chave de flexões fora de documentos
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; a chave ou seção fora do esquema reprova com CONFIGURACAO como desconhecida.

### Requirement: Chaves retiradas pela pasta por base
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; a chave ou seção fora do esquema reprova com CONFIGURACAO como desconhecida.

### Requirement: Chaves antigas dos protocolos retiradas
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; a chave ou seção fora do esquema reprova com CONFIGURACAO como desconhecida.

### Requirement: Nomes retirados pela refatoração terminológica
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; o nome fora da lista de comandos termina com USO pela recusa do parser.

### Requirement: Chaves retiradas pela refatoração terminológica
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; a chave ou seção fora do esquema reprova com CONFIGURACAO como desconhecida.

### Requirement: Nomes retirados pela organização por entidade
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; o nome fora da lista de comandos termina com USO pela recusa do parser.

### Requirement: Ações retiradas pela organização por entidade
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; o nome fora da lista de comandos termina com USO pela recusa do parser.

### Requirement: Prova da recusa dos nomes retirados
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; o autoteste prova a lista fechada de comandos, não a recusa de cada nome retirado.

### Requirement: Migração lê os arquivos anteriores por argumento
**Reason**: vale o estado atual; o histórico fica no git.
**Migration**: nenhuma; `termos migrar` sai (a migração já foi feita), e o nome termina com USO pela recusa do parser.

### Requirement: Manifesto e nova baixa
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Manifesto de execuções e nova baixa», com o texto vigente e a opção desconhecida como caso da recusa genérica.

### Requirement: Leitura do instantâneo com --copia
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Leitura do instantâneo por cópia», com o texto vigente e a opção desconhecida como caso da recusa genérica.
