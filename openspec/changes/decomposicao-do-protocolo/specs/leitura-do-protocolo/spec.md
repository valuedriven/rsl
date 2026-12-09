## MODIFIED Requirements

### Requirement: Arquivo do protocolo é parametrizado
O caminho de cada arquivo do protocolo de busca SHALL vir de `config.toml`, pelas chaves de
`[protocolo]` declaradas em `arquivos-do-protocolo`. Por localizarem o protocolo, esses
parâmetros MUST NOT ser sobrescritos pelo protocolo. O caminho do próprio `config.toml` é o
único fixado: a raiz do projeto.

#### Scenario: Outro arquivo de protocolo
- **WHEN** `config.toml` aponta `[protocolo] expressoes` para outro arquivo
- **THEN** todos os subcomandos leem as expressões desse arquivo, e `configuracao mostrar`
  exibe o caminho em uso

#### Scenario: Protocolo inexistente
- **WHEN** o caminho configurado de um arquivo do protocolo não existe
- **THEN** o subcomando termina com o código CONFIGURACAO e com erro que nomeia o caminho
  e a chave do `config.toml`

### Requirement: Facetas lidas da tabela
As facetas SHALL ser lidas da tabela "Facetas da questão de revisão" de `[protocolo] questoes`,
uma entrada por faceta com identificador, nome e âncora obrigatória. O identificador SHALL ter
a forma `FCTn`, em sequência a partir de FCT1, e o nome MUST NOT ser vazio. A âncora
obrigatória SHALL ser booleana. As âncoras são as facetas marcadas verdadeiras, na ordem do
arquivo. Hífen dentro do nome pertence ao nome.

#### Scenario: Protocolo atual
- **WHEN** o arquivo marca FCT1 e FCT2 como âncora e FCT3 e FCT4 como não âncora
- **THEN** as âncoras lidas são FCT1 e FCT2, e `configuracao mostrar` as exibe com origem no protocolo

#### Scenario: Nome com hífen
- **WHEN** o nome de FCT3 é "Práticas do processo de ensino-aprendizagem"
- **THEN** o nome lido é o texto inteiro do campo

### Requirement: Orientação lida do protocolo
A leitura SHALL exigir, em `[protocolo] revocacao`, as cinco dimensões `A` a `E`, cada uma uma
vez, com `Orientação` no domínio, e a orientação geral, presente e não vazia. A escada de
ajuste é opcional no arquivo. Violação MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a tabela,
a linha e o campo.

#### Scenario: Dimensão repetida
- **WHEN** a tabela das dimensões traz duas linhas `C`
- **THEN** a leitura reprova, nomeando a tabela, a linha e a dimensão repetida

#### Scenario: Protocolo sem a subseção
- **WHEN** `[protocolo] revocacao` não traz a escada de ajuste
- **THEN** a leitura do protocolo aprova, sem escada, e toda base com variante de classe
  `revocação` ou `precisão` reprova por degrau sem escada, nomeando `[protocolo] revocacao`

## REMOVED Requirements

### Requirement: Cabeçalho da tabela de expressões conferido
**Reason**: as expressões passam a TOML; não há cabeçalho de tabela.
**Migration**: o esquema de `[protocolo] expressoes` na gramática, conferido por
"Arquivo do protocolo fora do esquema reprova" (`arquivos-do-protocolo`).

### Requirement: Idiomas lidos do cabeçalho do quadro
**Reason**: o idioma passa a ser a chave da lista no quadro TOML.
**Migration**: "Quadro terminológico por faceta e idioma" (`arquivos-do-protocolo`).

### Requirement: Notas operacionais das expressões
**Reason**: a subseção Markdown deixa de existir.
**Migration**: campo de prosa de `[protocolo] expressoes`, em "Prosa do protocolo é texto
humano" (`arquivos-do-protocolo`).

### Requirement: Termos do quadro separados por vírgula
**Reason**: cada célula passa a lista TOML; não há separador.
**Migration**: "Quadro terminológico por faceta e idioma" (`arquivos-do-protocolo`).

### Requirement: Quadro terminológico identificado pelo título
**Reason**: o quadro se identifica pelo campo `faceta`, sem título `QTn (FCTn)`.
**Migration**: "Quadro terminológico por faceta e idioma" (`arquivos-do-protocolo`), que
reprova quadro ausente, repetido ou de faceta inexistente.

### Requirement: Linhas do controle terminológico pela natureza do termo
**Reason**: as linhas passam a campos `livre`, `descritores` e `relacionados`, sem rótulo
Markdown.
**Migration**: "Quadro terminológico por faceta e idioma" (`arquivos-do-protocolo`), que
reprova linha ausente; campo desconhecido reprova pelo esquema.
