## MODIFIED Requirements

### Requirement: Arquivos de entrada e de saída lidos da configuração
A derivação, a recuperação das sementes, a fidelidade, a sensibilidade e o instrumento de recuperação das sementes
SHALL obter do `config.toml` o caminho de cada arquivo que leem ou gravam. Isso inclui
o registro das execuções (`[execucao] registro`), o cache das exportações
(`[temporarios] execucoes`), o arquivo de sementes (`[protocolo] sementes`), o instantâneo da
coleção do Zotero (`[temporarios] zotero`, lido só com `--copia`), as saídas regeneráveis na
pasta de `[saidas]`, dentro de `[temporarios] pasta`, e o arquivo de sensibilidade
(`[execucao] sensibilidade`). Sem `--copia`, as sementes SHALL ser lidas do Zotero vivo pela
via de `[zotero] acesso`, e não do arquivo de `[temporarios] zotero`.

#### Scenario: Registro em outro caminho
- **WHEN** o `config.toml` aponta o registro das execuções para outro caminho
- **THEN** `execucoes importar`, `execucoes obter`, `registros deduplicar`, `expressoes derivar`,
  `registros derivar`, `filtragem derivar` e `dados validar` leem e gravam esse caminho, e as
  mensagens o nomeiam

#### Scenario: Cache em outro caminho
- **WHEN** `[temporarios] execucoes` aponta outra pasta
- **THEN** `execucoes importar` e `execucoes obter` gravam nela, e as análises a leem

#### Scenario: Arquivo de sementes em outro caminho
- **WHEN** `[protocolo] sementes` aponta outro arquivo
- **THEN** `cobertura ensaiar` e `recuperacao medir` leem as sementes desse arquivo

#### Scenario: Chave antiga do arquivo de conferência
- **WHEN** o `config.toml` traz a chave `[dados] sementes`
- **THEN** a configuração reprova, nomeando a chave, como as demais chaves fora do esquema

#### Scenario: Cópia da coleção em outro caminho
- **WHEN** `[temporarios] zotero` aponta outro arquivo
- **THEN** `cobertura ensaiar`, `recuperacao medir` e `sementes sincronizar --gravar` leem e
  gravam esse arquivo

#### Scenario: Saídas da derivação fora de data/
- **WHEN** `expressoes derivar`, `registros derivar` e `filtragem derivar` rodam com a
  configuração do projeto
- **THEN** `contagens_busca.csv`, `registros.csv` e `ordem_filtragem.csv` são gravados na
  pasta de `[saidas]`, e nenhum deles se grava em pasta versionada

#### Scenario: Instantâneo em outro caminho
- **WHEN** `[temporarios] zotero` aponta outro arquivo e se executa uma análise com `--copia`
- **THEN** as sementes são lidas desse arquivo, sem acesso ao Zotero

### Requirement: Saídas preservadas
Para o protocolo e a configuração atuais, o **conteúdo** das saídas da derivação, da
recuperação das sementes, da fidelidade e da sensibilidade MUST ser idêntico ao anterior à mudança.
Ficam fora dessa exigência só estas exceções:

- a redação da coluna `facetas_exigidas` de `contagens_busca.csv`, que passa à forma
  estrita (`FCT1 AND FCT2 AND (FCT3 OR FCT4)`) por decisão do pesquisador;
- a grafia das siglas das bases, que passa a ser a do protocolo (`wos`, `scopus`, `eric`,
  `brapci`);
- na recuperação das sementes, o relato único e o casamento por prefixo, que deixa de entrar no
  numerador e passa a ser relatado como indício;
- o **nome** dos arquivos de saída, que segue a convenção de nomes da interface de comando
  e vem do `config.toml` (`fidelidade_EB<n>.csv` passa a `fidelidade_eb<n>.csv`);
- as facetas reconhecidas pelo casamento local, que passam a vir dos termos da base, e o
  que delas depende (colunas `facetas` e `expressoes` de `registros.csv`, contagens
  derivadas, ordem de triagem, conjunto derivado da fidelidade);
- os registros lidos pela derivação, pela fidelidade e pela recuperação das sementes, que passam a ser só
  os da executada, e as contagens, a ordem de triagem e a recuperação das sementes que deles dependem;
- na recuperação das sementes, a semente cujo DOI aparece na exportação, que passa a contar como
  recuperada mesmo sem casamento exato de título;
- a sensibilidade, que passa a gravar `sensibilidade_<base>.toml` só com a amostra, em
  ordem de leitura, com a perda completa e a visão de leitura em `[saidas]`; a classificação
  do pesquisador é preservada pela regravação, e o conteúdo do CSV anterior (a perda
  inteira) não se compara;
- a origem das sementes, que passa a ser a leitura viva do Zotero por padrão ou o instantâneo
  com `--copia`, sem mudar o conteúdo quando as duas leituras trazem os mesmos itens.

#### Scenario: Mesmo resultado
- **WHEN** a prova da composição, as deriváveis e o mapa de bases são calculados antes e
  depois da mudança
- **THEN** os valores coincidem, comparadas as siglas sem distinção de caixa

#### Scenario: Aderência preservada nos casamentos exatos
- **WHEN** a recuperação das sementes é calculada antes e depois da mudança, com os mesmos registros
- **THEN** o total de sementes recuperadas por casamento exato coincide, e o relato único e o
  indício por prefixo são a forma atual

#### Scenario: Mesmo conteúdo com outro nome
- **WHEN** a derivação e a fidelidade rodam antes e depois da mudança sobre as mesmas
  exportações sintéticas
- **THEN** cada arquivo de saída tem conteúdo idêntico byte a byte ao correspondente
  anterior, que pode ter outro nome

#### Scenario: Sensibilidade preservada
- **WHEN** a sensibilidade roda sobre as mesmas exportações, com as mesmas sementes lidas do
  Zotero vivo ou do instantâneo
- **THEN** o arquivo é `sensibilidade_<base>.toml`, só com a amostra, e a classificação das
  chaves que continuam na perda é preservada
