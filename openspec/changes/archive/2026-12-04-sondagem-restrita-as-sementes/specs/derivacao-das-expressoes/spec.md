## RENAMED Requirements

- FROM: `### Requirement: Facetas do instrumento de aderência vêm do protocolo`
- TO: `### Requirement: Facetas do instrumento de recuperação das sementes vêm do protocolo`

- FROM: `### Requirement: Aderência relatada sobre o conjunto`
- TO: `### Requirement: Recuperação das sementes relatada sobre o conjunto`

## MODIFIED Requirements

### Requirement: Bases vêm do protocolo
As bases usadas na derivação e no instrumento de recuperação das sementes — sigla e identificador `BDn` —
SHALL vir da tabela "Bases de dados" do protocolo, e o procedimento de busca, da sigla; o código MUST NOT
fixar lista nem mapa de bases. A base é escolhida na linha de comando pela sigla ou pelo
identificador.

#### Scenario: Sigla de uma base
- **WHEN** a tabela declara `BD3` com sigla `eric`
- **THEN** a derivação e o instrumento de recuperação das sementes usam `eric` para a base, e
  `--base eric` e `--base BD3` selecionam a mesma base

#### Scenario: Base desconhecida na linha de comando
- **WHEN** se pede uma base que não é sigla nem identificador da tabela
- **THEN** o script termina com erro que lista as siglas e os identificadores lidos

### Requirement: Facetas do instrumento de recuperação das sementes vêm do protocolo
As facetas usadas por `cobertura ensaiar` SHALL vir das facetas lidas do protocolo, na ordem
declarada, e as âncoras SHALL vir da marca de âncora dessas facetas; o código MUST NOT
fixar a lista de facetas nem a de âncoras.

#### Scenario: Facetas lidas
- **WHEN** o protocolo declara FCT1 a FCT4
- **THEN** o instrumento usa FCT1 a FCT4, nessa ordem

#### Scenario: Âncoras lidas
- **WHEN** o protocolo marca FCT1 e FCT2 como âncoras
- **THEN** a cobertura lexical usa FCT1 e FCT1 AND FCT2, sem lista fixa no código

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
  ordem de leitura, com a perda completa e a visão de leitura em `tmp/`; a classificação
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

### Requirement: Casamento por prefixo é indício

`recuperacao medir` SHALL imprimir o casamento por prefixo de título como indício e MUST NOT
contá-lo no numerador da recuperação das sementes. A semente só conta como recuperada por casamento exato
de título ou pelo DOI.

#### Scenario: Prefixo não entra no numerador
- **WHEN** uma semente só casa com um registro por prefixo de título
- **THEN** o relato a marca como indício e não a conta como recuperada

#### Scenario: Prefixo confirmado pelo DOI
- **WHEN** uma semente casa com um registro por prefixo de título e o DOI do registro é o da
  semente
- **THEN** a semente conta como recuperada, pelo DOI

### Requirement: Recuperação das sementes relatada sobre o conjunto
A recuperação das sementes SHALL relatar a recuperação do conjunto-semente com um único numerador e
denominador e SHALL compará-la ao limiar de recuperação das sementes, identificando-a como a que decide a
passagem.

#### Scenario: Relato único
- **WHEN** há 10 sementes, das quais 8 recuperadas
- **THEN** o relato mostra 8/10, comparado ao limiar, como a recuperação das sementes que decide a
  passagem

#### Scenario: Abaixo do limiar
- **WHEN** a recuperação do conjunto fica abaixo do limiar
- **THEN** o relato declara a recuperação das sementes abaixo do limiar

### Requirement: Arquivos de entrada e de saída lidos da configuração
A derivação, a recuperação das sementes, a fidelidade, a sensibilidade e o instrumento de recuperação das sementes
SHALL obter do `config.toml` o caminho de cada arquivo que leem ou gravam. Isso inclui
o registro das execuções (`[dados] registro`), o cache das exportações
(`[dados] execucoes`), o arquivo de sementes (`[documentos] sementes`), a cópia da
coleção do Zotero (`[dados] zotero`), as saídas regeneráveis na pasta de `[saidas]`, dentro
de `[dados] temporarios`, e o arquivo de sensibilidade de `[analise]`.

#### Scenario: Registro em outro caminho
- **WHEN** o `config.toml` aponta o registro das execuções para outro caminho
- **THEN** `busca importar`, `busca obter`, `busca deduplicar`, `busca derivar` e
  `dados conferir` leem e gravam esse caminho, e as mensagens o nomeiam

#### Scenario: Cache em outro caminho
- **WHEN** `[dados] execucoes` aponta outra pasta
- **THEN** `busca importar` e `busca obter` gravam nela, e as análises a leem

#### Scenario: Arquivo de sementes em outro caminho
- **WHEN** `[documentos] sementes` aponta outro arquivo
- **THEN** `cobertura ensaiar` e `recuperacao medir` leem as sementes desse arquivo

#### Scenario: Chave antiga do arquivo de conferência
- **WHEN** o `config.toml` traz a chave `[dados] sementes`
- **THEN** a configuração reprova, nomeando a chave, como as demais chaves fora do esquema

#### Scenario: Cópia da coleção em outro caminho
- **WHEN** `[dados] zotero` aponta outro arquivo
- **THEN** `cobertura ensaiar`, `recuperacao medir` e `sementes sincronizar --gravar` leem e
  gravam esse arquivo

#### Scenario: Saídas da derivação fora de data/
- **WHEN** `busca derivar` roda com a configuração do projeto
- **THEN** `registros.csv`, `contagens_busca.csv` e `ordem_triagem.csv` são gravados em
  `tmp/`, e nenhum deles se grava em `data/`

### Requirement: Corpus da derivação é a executada
`busca derivar`, o conjunto derivado de `conferencia fidelidade` e `recuperacao medir` SHALL
ler só as execuções registradas da expressão executada. As execuções da sonda e das
expressões de conferência MUST NOT entrar nos registros, nas contagens, na ordem de
triagem nem na recuperação das sementes. `conferencia sensibilidade` SHALL continuar lendo a executada e
a sonda.

#### Scenario: Registro só da sonda
- **WHEN** a base tem EB4 e EB5 registradas, e um registro está só na exportação da EB5
- **THEN** esse registro não aparece em `registros.csv` nem em `ordem_triagem.csv`, e a
  contagem da executada em `contagens_busca.csv` é igual ao número de registros únicos da
  EB4

#### Scenario: Semente só na sonda
- **WHEN** uma semente aparece só na exportação da EB5
- **THEN** `recuperacao medir` não a conta como recuperada

#### Scenario: Execução direta da expressão de conferência
- **WHEN** a EB2 está registrada com exportação própria
- **THEN** `busca derivar` não lê essa exportação, e as contagens brutas não a somam;
  `conferencia fidelidade <base> EB2 <arquivo>` lê o arquivo como execução direta e compara
  com o conjunto derivado da EB4 da mesma base

#### Scenario: Sensibilidade inalterada
- **WHEN** a base tem EB4 e EB5 registradas
- **THEN** `conferencia sensibilidade` mede a perda da EB5 para a EB4 como antes

### Requirement: Relato das execuções lidas
`busca derivar`, `conferencia fidelidade` e `recuperacao medir` SHALL relatar, antes do
resultado, as execuções lidas e as registradas que deixaram de fora, cada uma com a
expressão e o motivo.

#### Scenario: Execuções deixadas de fora
- **WHEN** a base tem EB2, EB3, EB4 e EB5 registradas e se executa `busca derivar`
- **THEN** o relato lista a EB4 como lida, e a EB2, a EB3 e a EB5 como deixadas de fora,
  a EB5 como sonda e as outras como execução direta de conferência

### Requirement: Autoteste prova o casamento e o corpus
O autoteste SHALL provar, com registros sintéticos e termos lidos da composição, que o
casamento local reconhece um plural que o sufixo `s`/`es` não alcança, e que um registro só
da sonda fica fora das contagens, da ordem de triagem e da recuperação das sementes.

#### Scenario: Volta do sufixo aproximado
- **WHEN** o casamento local volta a usar os termos do protocolo com sufixo `s`/`es`
- **THEN** o autoteste falha no caso do plural irregular

#### Scenario: Sonda de volta ao corpus
- **WHEN** a derivação volta a ler todas as execuções registradas
- **THEN** o autoteste falha no caso do registro só da sonda

### Requirement: Recuperação da semente pelo DOI
`recuperacao medir` SHALL contar como recuperada a semente cujo DOI, comparado em caixa baixa
e sem prefixo de URL, aparece num registro da exportação da executada, e SHALL relatar se a
semente foi recuperada pelo título, pelo DOI ou pelos dois.

#### Scenario: Título divergente, mesmo DOI
- **WHEN** o título do registro exportado difere do título do item do Zotero e o DOI é o
  mesmo
- **THEN** a semente conta como recuperada, e o relato diz que foi pelo DOI

### Requirement: Recorte local na leitura das exportações
Na base que declara o recorte temporal com `destino = "local"`, toda leitura das exportações
registradas da base SHALL retirar os registros com ano fora do intervalo do protocolo antes do
uso, em `busca derivar`, `recuperacao medir`, `recuperacao diagnosticar`, `conferencia
fidelidade`, `conferencia sensibilidade`, `conferencia simular` e `busca indicadores`.
Registro sem ano legível MUST ser mantido e marcado, como na regra geral. Nas demais bases, a
leitura não muda.

#### Scenario: Perda da sonda sem registros antigos
- **WHEN** a EB5 da ERIC exportada sem filtro de data traz registros de 2005 que a EB4 não
  traz
- **THEN** `conferencia sensibilidade eric` não os conta na perda nem os põe na amostra

#### Scenario: Aderência com recorte local
- **WHEN** uma semente esperada na ERIC está na exportação da EB4 com ano 2019
- **THEN** `recuperacao medir` a conta como recuperada, e registro de 2010 da mesma exportação
  não entra no corpus da derivação

#### Scenario: Ano ilegível
- **WHEN** um registro da exportação da ERIC não tem ano legível
- **THEN** ele é mantido e marcado `ano ausente`, como nas demais bases

#### Scenario: Base com filtro na busca
- **WHEN** a WoS declara CE1 com `destino = "consulta"`
- **THEN** a leitura das exportações da WoS não retira registro, e registro fora do intervalo
  segue relatado pela conferência do recorte

### Requirement: Autoteste prova o recorte local
O autoteste SHALL provar, com exportações sintéticas, que o recorte local retira o registro
fora do intervalo na derivação, na recuperação das sementes, na fidelidade, na sensibilidade, na simulação e
nos indicadores, mantém o registro sem ano e não age em base sem o destino `local`; cada caso
MUST falhar com o recorte local desligado.

#### Scenario: Recorte local desligado
- **WHEN** o recorte local é desligado
- **THEN** o caso da perda da sonda com registro anterior ao intervalo falha

## REMOVED Requirements

### Requirement: Intervalo de confiança da aderência

**Reason**: O relato deixou de exibir intervalo de Wilson a 95% por decisão do pesquisador de
2026-12-02 (`data/historico.md`); o código calcula só a proporção, o numerador e o denominador,
e não tem como cumprir a exigência.

**Migration**: Nenhuma ação necessária: `recuperacao medir` continua relatando a proporção
única do conjunto e a comparação com o limiar de recuperação das sementes. Quem precisar da
precisão da estimativa consulta os registros das execuções; o relatório não exibe intervalo.
