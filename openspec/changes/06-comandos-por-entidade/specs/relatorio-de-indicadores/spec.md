## MODIFIED Requirements

### Requirement: Comando do relatório
`python3 -m rsl indicadores gerar [--base BASE] [--rebaixar] [--copia]` SHALL, por padrão,
ler as sementes da coleção viva do Zotero, pela via de `[zotero] acesso`, e, com `--copia`,
ler o instantâneo de `[temporarios] zotero`, sem acesso à rede. O comando SHALL conferir com o
Zotero as cópias das execuções que lê, baixando só as desatualizadas, ou todas com
`--rebaixar`; a conferência MUST NOT alcançar o instantâneo das sementes, que `--rebaixar` não
baixa nem regrava. Em seguida SHALL calcular os indicadores, imprimi-los e gravar o relatório
em `[saidas] indicadores`, de forma atômica. Sem `--base`, cobre todas as bases da tabela do
protocolo e a união. Com `--base`, só a base. O comando MUST NOT acessar fonte externa além
do Zotero. Ele lê também:
- os `execucoes.toml` das pastas das bases (`[execucao] buscas`);
- o arquivo de sementes;
- a amostra classificada.

O relatório SHALL nomear, para cada biblioteca, a versão conferida e a data e hora da
conferência, e SHALL dizer a origem das sementes: Zotero vivo, com via, coleção, versão e data
e hora, ou instantâneo, com via e data e hora.

#### Scenario: Relatório de todas as bases
- **WHEN** se executa `indicadores gerar`
- **THEN** a saída e a saída de `[saidas] indicadores` trazem uma seção por base e a seção da união,
  com a versão de cada biblioteca do Zotero conferida e a hora da conferência, e a origem das
  sementes lidas

#### Scenario: Cache ausente
- **WHEN** a cópia de uma execução registrada não está em `[temporarios] execucoes`
- **THEN** o comando a baixa do Zotero, com marcador, e calcula

#### Scenario: Relatório com o instantâneo
- **WHEN** se executa `indicadores gerar --copia` com o instantâneo presente e o Zotero
  desligado
- **THEN** as sementes vêm do instantâneo, e as cópias de execução são conferidas como no
  padrão; sem como conferi-las, o comando sai com FONTE_EXTERNA

#### Scenario: Relatório sem sementes
- **WHEN** o Zotero não responde e se executa `indicadores gerar` sem `--copia`
- **THEN** o comando sai com FONTE_EXTERNA antes de calcular, sem usar o instantâneo existente
