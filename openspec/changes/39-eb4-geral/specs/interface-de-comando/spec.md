## ADDED Requirements

### Requirement: Papel da geral e perda da restrição nas saídas
A expressão de classe `geral` SHALL ser nomeada "geral", e as de classe `complementar`,
"complementar", na ajuda, nas
mensagens, nos relatórios, nos arquivos gravados e nos cabeçalhos que os comandos escrevem, e
`geral` nas chaves de saída legível por máquina (`--json`). O conjunto dos registros da
geral fora da união das complementares SHALL ser nomeado "perda da restrição". Nenhuma saída
de comando MUST nomear um papel de controle nem usar "sonda" para designar papel de expressão.
"Sondagem" continua designando só a sondagem de sintaxe da base.

#### Scenario: Configuração com a geral
- **WHEN** se executa `python3 -m rsl projeto mostrar --configuracao`
- **THEN** a saída traz a geral e as complementares declaradas, com a origem `protocolo (classe)`, e não traz
  `controle` nem `sonda`

#### Scenario: Relatório com a perda da restrição
- **WHEN** se executa `python3 -m rsl indicadores gerar`
- **THEN** o relatório nomeia a perda da restrição da geral às complementares, e as palavras "sonda" e
  "expressão de controle" não aparecem nele

#### Scenario: Nome da perda por construção
- **WHEN** o autoteste troca, numa cópia, o nome declarado da perda da restrição
- **THEN** a ajuda e o relatório sintético passam a exibir o nome trocado, o que prova que
  nenhum literal está repetido fora da declaração

## MODIFIED Requirements

### Requirement: Ajuda do ensaio seco com cobertura lexical
A ajuda de `termos ensaiar` SHALL nomear o comando como cobertura lexical em dry run, sobre
as sementes lidas do Zotero (a coleção viva por padrão, o instantâneo com `--copia`), e as
composições que ele relata (facetas âncora, geral e restrição às complementares), e SHALL
dizer que o dry run é distinto da recuperação das sementes de `indicadores medir --recuperacao`, a única que
se compara ao limiar, e que o comando não grava arquivo.

#### Scenario: Ajuda do ensaio
- **WHEN** se executa `python3 -m rsl termos ensaiar -h`
- **THEN** a ajuda traz a marca "dry run", a distinção para a recuperação das sementes de
  `indicadores medir --recuperacao` e o `--copia` como leitura do instantâneo

#### Scenario: Ensaio seco com cobertura lexical
- **WHEN** se executa `python3 -m rsl termos ensaiar`
- **THEN** o bloco de cobertura lexical (dry run) é impresso e nenhum arquivo é gravado

### Requirement: Convenção de nomes
Os subcomandos SHALL ser `<componente> <ação> [opções]`, com a ação no infinitivo, em
português e sem acento, e o componente um nó da hierarquia revisão → entidade → componente,
da lista fechada de componentes. Não há exceção: todo subcomando tem componente e ação, e
nenhum tem argumento posicional. Os arquivos que os subcomandos gravam SHALL seguir estas
regras:

- `snake_case`, em português e sem acento;
- o nome é o substantivo do conteúdo;
- quando há um arquivo por chave (expressão, base), o sufixo é a chave em minúsculas, e
  com duas chaves, a base antes da expressão (`fidelidade_wos_<expressão>.csv`,
  `sensibilidade_wos.toml`).

O nome de cada arquivo de entrada e de saída SHALL vir do `config.toml`: o das saídas
regeneráveis, de `[saidas]`; o do juízo do pesquisador sobre os resultados, de `[execucao] sensibilidade`.

#### Scenario: Saída por expressão
- **WHEN** `indicadores medir --fidelidade --base wos --expressao <complementar> --arquivo e.ris` confere essa
  complementar na WoS
- **THEN** a saída gravada se chama `fidelidade_wos_<id da complementar em minúsculas>.csv`

#### Scenario: Planilha de validação
- **WHEN** a configuração é a do projeto
- **THEN** o arquivo de termos, que guarda também a consulta de cada termo, se chama
  `controle_terminologico.toml`, e não há registro de consultas nem arquivo de resultado técnico

#### Scenario: Ação nominal recusada
- **WHEN** se tenta registrar um comando cuja ação é substantivo, como a validação do
  componente `termos`
- **THEN** o nome canônico é `termos validar`, e o substantivo não é aceito como comando

#### Scenario: Arquivo de sensibilidade
- **WHEN** `indicadores medir --sensibilidade --base wos` grava a amostra da WoS
- **THEN** o arquivo se chama `sensibilidade_wos.toml` e o nome vem de `[execucao] sensibilidade`

#### Scenario: Saídas da sensibilidade
- **WHEN** `indicadores medir --sensibilidade --base wos` roda
- **THEN** a visão de leitura se chama `leitura_sensibilidade_wos.md` e a perda
  `perda_wos.csv`, com os nomes de `[saidas] leitura_sensibilidade` e `[saidas] perda`

### Requirement: Versões das execuções
`buscas versionar [--base BASE] [--expressao EXPRESSAO]` SHALL listar, por par, as execuções ativas, vencidas e
expurgadas, com data e identificador, e as divergências entre o estado gravado e a versão
calculada. Sem `--gravar`, MUST NOT gravar arquivo, MUST NOT escrever no Zotero e SHALL sair com
OK. Com `--gravar`, SHALL gravar `estado`, mover as coleções vencidas para `obsoletas` e devolver
à base a coleção ativa que estiver em `obsoletas`.

#### Scenario: Ajuda das versões
- **WHEN** se executa `python3 -m rsl buscas versionar -h`
- **THEN** a ajuda mostra `--gravar`, a base e a expressão opcionais, e diz que, sem `--gravar`,
  nada é gravado no registro nem no Zotero

#### Scenario: Plano das versões
- **WHEN** se executa `buscas versionar` com execuções ativas e vencidas no registro
- **THEN** a saída lista cada par com as ativas, as vencidas e as expurgadas, e não grava nada

#### Scenario: Gravação das versões
- **WHEN** se executa `buscas versionar --gravar`
- **THEN** o `estado` de cada execução coincide com a versão calculada, e as coleções vencidas
  estão em `obsoletas`

#### Scenario: Filtro por base e expressão
- **WHEN** se executa `buscas versionar --base wos --expressao <id da geral>`
- **THEN** a saída trata só do par formado pela base `wos` e pela geral

#### Scenario: Versão impossível de gravar
- **WHEN** um par não tem versão ativa porque a execução mais recente tem status inválido
- **THEN** `buscas versionar --gravar` sai com REPROVADO e nomeia a execução

#### Scenario: Base inexistente
- **WHEN** se executa `buscas versionar --base base-inexistente`
- **THEN** a saída tem o código DADOS e nomeia a base

### Requirement: Uma regra por opção
Uma opção SHALL ter o mesmo nome, o mesmo placeholder, a mesma aridade e o mesmo significado
em todo subcomando que a aceita. `--data-hora DATA_HORA` MUST ser obrigatória em todo
registro e MUST NOT ter padrão.

#### Scenario: Importação sem data e hora
- **WHEN** se executa `buscas importar --base wos --expressao <id da geral> --arquivo e.ris
  --retorno 98 --sem-filtro --gravar` sem `--data-hora`
- **THEN** a saída tem o código USO, nada é importado no Zotero e o registro das execuções
  não muda

#### Scenario: Prova por construção
- **WHEN** o autoteste declara numa cópia da tabela a mesma opção com dois placeholders
- **THEN** a montagem da tabela reprova, nomeando a opção e os dois comandos

## REMOVED Requirements

### Requirement: Papel da expressão de controle nas saídas
**Reason**: Não há expressão de controle.
**Migration**: "Papel da geral e perda da restrição nas saídas".
