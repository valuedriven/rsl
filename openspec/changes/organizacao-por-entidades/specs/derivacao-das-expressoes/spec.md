## MODIFIED Requirements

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
  inteira) não se compara.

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
- **WHEN** a sensibilidade roda sobre as mesmas exportações, com a mesma cópia das sementes
- **THEN** o arquivo é `sensibilidade_<base>.toml`, só com a amostra, e a classificação das
  chaves que continuam na perda é preservada

### Requirement: Arquivos de entrada e de saída lidos da configuração
A derivação, a recuperação das sementes, a fidelidade, a sensibilidade e o instrumento de recuperação das sementes
SHALL obter do `config.toml` o caminho de cada arquivo que leem ou gravam. Isso inclui
o registro das execuções (`[execucao] registro`), o cache das exportações
(`[temporarios] execucoes`), o arquivo de sementes (`[protocolo] sementes`), a cópia da
coleção do Zotero (`[temporarios] zotero`), as saídas regeneráveis na pasta de `[saidas]`, dentro
de `[temporarios] pasta`, e o arquivo de sensibilidade (`[execucao] sensibilidade`).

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

### Requirement: Retorno declarado obrigatório no registro de execução
`execucoes importar` SHALL exigir `--retorno` na validação de argumentos. Sem ele, o
subcomando MUST sair com USO antes de ler qualquer arquivo, e nada é registrado. A ajuda
(`-h`) SHALL apresentar `--retorno` como obrigatório.

#### Scenario: Sem retorno
- **WHEN** `execucoes importar wos EB4 exportacao.txt` é executado sem `--retorno`
- **THEN** o subcomando sai com USO, nomeia `--retorno` como argumento exigido, e o
  registro das execuções não muda

#### Scenario: Ajuda
- **WHEN** `execucoes importar -h` é executado
- **THEN** a sinopse mostra `--retorno RETORNO` fora de colchetes

#### Scenario: Retorno no arquivo novo
- **WHEN** `execucoes importar` conclui uma execução com `--retorno 49`
- **THEN** a entrada no arquivo de `[execucao] registro` traz `retorno` igual a 49

### Requirement: Registro de execução ausente remete à primeira execução registrada
Quando `[execucao] registro` não existe, `pendencias mostrar` SHALL relatar a ausência e orientar o
registro da primeira execução com `execucoes importar`. A orientação MUST NOT mandar
reconstituir o registro a partir dos procedimentos de busca ou da memória.

#### Scenario: Registro ausente
- **WHEN** `pendencias mostrar` é executado sem o arquivo de `[execucao] registro`
- **THEN** a linha da ausência nomeia `execucoes importar` e não contém "reconstitua"

### Requirement: Fidelidade recusa execução defasada
`fidelidade medir` MUST recusar com REPROVADO, antes de gravar as divergências, quando
alguma execução lida está defasada: as da executada que formam o conjunto derivado e, sem
ARQUIVO, as da execução direta. Defasada é a execução com texto registrado diferente do
texto vigente da expressão na fonte da base, ou sem texto registrado. A recusa SHALL nomear
base, expressão, execução e motivo.

#### Scenario: Executada defasada
- **WHEN** a EB4 da WoS está registrada com o texto de antes da mudança das STRs e se
  executa `fidelidade medir wos EB2`
- **THEN** o comando sai com REPROVADO, nomeia a EB4 da WoS e o motivo, e não imprime a
  divergência nem grava a saída de `[saidas] fidelidade` da WoS e da EB2

#### Scenario: Execução direta defasada
- **WHEN** a EB4 da WoS está vigente, a EB2 registrada não, e não se dá arquivo
- **THEN** o comando sai com REPROVADO, nomeando a EB2 da WoS

#### Scenario: Arquivo explícito
- **WHEN** se dá ARQUIVO e a EB4 da base está vigente
- **THEN** o arquivo é lido como execução direta sem conferência de texto, e a fidelidade é
  medida como antes da mudança

#### Scenario: Arquivo explícito com a executada defasada
- **WHEN** se dá ARQUIVO e a EB4 da base está defasada
- **THEN** o comando sai com REPROVADO, nomeando a EB4
