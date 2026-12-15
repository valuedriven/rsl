## MODIFIED Requirements

### Requirement: Comando do relatório
`python3 -m rsl indicadores gerar [--base BASE] [--rebaixar] [--copia]` SHALL, por padrão,
ler as sementes da coleção viva do Zotero, pela via de `[zotero] acesso`, e, com `--copia`,
ler o instantâneo de `[temporarios] zotero`, sem acesso à rede. O comando SHALL ler as cópias
das execuções pelo ponto único de `acesso-ao-zotero`: conferidas com o Zotero, baixando só as
desatualizadas ou ausentes, ou todas com `--rebaixar`; com `--copia`, lidas como estão, sem
acesso à rede. A conferência MUST NOT alcançar o instantâneo das sementes, que `--rebaixar`
não baixa nem regrava. Em seguida SHALL calcular os indicadores, imprimi-los e gravar o
relatório em `[saidas] indicadores`, de forma atômica. Sem `--base`, cobre todas as bases da
tabela do protocolo e a união. Com `--base`, só a base. O comando MUST NOT acessar fonte
externa além do Zotero. Ele lê também:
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
- **THEN** as sementes vêm do instantâneo, as cópias de execução presentes são lidas como
  estão e relatadas não verificadas, as ausentes saem como defasagem, e nada acessa a rede

#### Scenario: Relatório sem sementes
- **WHEN** o Zotero não responde e se executa `indicadores gerar` sem `--copia`
- **THEN** o comando sai com FONTE_EXTERNA antes de calcular, sem usar o instantâneo existente

### Requirement: Indicador sem exportação no cache
Indicador que lê os registros de uma execução cuja exportação a leitura não obteve — ausente
no cache e não baixada, porque o Zotero não respondeu ou o comando roda com `--copia` — MUST
NOT trazer valor, numerador nem leitura da regra, e SHALL nomear as execuções sem exportação e
o comando que a reobtém, com a base, a expressão e a execução. A marca `defasado`, quando
também couber, SHALL ser mantida. A ausência da exportação MUST NOT ser lida como zero
registro.

#### Scenario: Cache ausente
- **WHEN** a recuperação das sementes da WoS lê execuções vigentes cujas exportações não
  estão no cache e o Zotero não responde
- **THEN** o indicador sai não medido, sem valor, e nomeia as execuções sem exportação e o
  comando de reobtenção

#### Scenario: Cache ausente e texto defasado
- **WHEN** a execução da EB4 da Scopus tem texto diferente do vigente, a exportação não está
  no cache e o Zotero não responde
- **THEN** o indicador sai `defasado`, sem valor, nomeando a execução defasada e a exportação
  ausente

#### Scenario: Autoteste da exportação ausente
- **WHEN** o autoteste remove do cache a exportação de uma execução vigente, sem Zotero que
  responda
- **THEN** a recuperação das sementes sai sem valor; com a regra desligada, sai com valor zero
  e o caso falha
