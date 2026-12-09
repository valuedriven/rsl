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
obrigatória SHALL ser booleana, sem grafia nem caixa a conferir. As âncoras são as facetas marcadas verdadeiras, na ordem do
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

### Requirement: Tabela de facetas fora da forma reprova
Valor de âncora que não é booleano, nome vazio, identificador fora da forma ou fora de
sequência e tabela sem nenhuma âncora MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a
faceta ou a tabela.

#### Scenario: Âncora fora do domínio
- **WHEN** o campo `ancora` de FCT2 traz `"Talvez"`, e não um booleano
- **THEN** a leitura reprova, nomeando FCT2 e `[protocolo] questoes`

#### Scenario: Nenhuma âncora
- **WHEN** todas as facetas têm `ancora = false`
- **THEN** a leitura reprova, nomeando a tabela de facetas

### Requirement: Termo em uma única linha do QT
O mesmo termo, comparado na forma normalizada, MUST NOT constar mais de uma vez da mesma
célula nem de mais de uma linha do mesmo QT no mesmo idioma. A mesma forma MUST NOT constar
também de mais de um idioma do mesmo QT, comparada com o acento preservado. A duplicata MUST
reprovar em `--conferir`, nomeando a faceta, o idioma ou os idiomas, o termo e a célula ou as
células. A definição de duplicata e a precedência da remoção são as dos requisitos "Duplicata
no QT" e "Precedência e remoção da duplicata", de `validacao-terminologica`; `--conferir` só
reprova, sem escolher sobrevivente.

#### Scenario: Termo livre e descritor ao mesmo tempo
- **WHEN** `ontology` consta das linhas "Termo livre" e "Descritores correspondentes" do QT1,
  em `en`
- **THEN** `--conferir` reprova, nomeando FCT1, `en`, `ontology` e as duas linhas

#### Scenario: Termo repetido na mesma célula
- **WHEN** a lista `livre` de FCT1 em `pt` traz `ontologia` e `Ontologia`
- **THEN** `--conferir` reprova, nomeando FCT1, `pt`, `ontologia` e a linha "Termo livre"

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `educacional` consta da linha "Termo livre" do QT2 em `pt` e em `es`
- **THEN** `--conferir` reprova, nomeando QT2, `educacional` e as duas células

#### Scenario: Mesma forma em linhas diferentes entre idiomas
- **WHEN** `ambiente educacional` está em "Termo livre" no `pt` e em "Descritores
  correspondentes" no `es` do QT4
- **THEN** `--conferir` reprova, nomeando QT4, a forma e as duas células

#### Scenario: Acento distingue a forma
- **WHEN** `taxonomia` está no `pt` e `taxonomía` no `es` do mesmo QT
- **THEN** `--conferir` não reprova por duplicata

### Requirement: Marcador sem equivalente na célula do QT
A gramática SHALL declarar o marcador "sem equivalente", com duas grafias (`—` e `-`), que só
pode ocupar sozinho a lista de um idioma diferente do nativo. O marcador MUST NOT ser lido como termo: não entra no quadro da
faceta, na STR, no registro da validação, na padronização nem na conferência de repetição.
Marcador ao lado de termo, ou na coluna nativa, MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando
o QT, a linha e o idioma.

#### Scenario: Marcador sozinho
- **WHEN** a lista `en` de `relacionados` de FCT1 traz só o marcador
- **THEN** a leitura aceita a lista, o quadro de FCT1 em `en` não ganha termo, e a STR1 e o
  registro ficam como sem a célula

#### Scenario: Hífen sozinho
- **WHEN** a lista `en` de `relacionados` de FCT1 traz só `-`
- **THEN** a leitura a trata como a lista com `—`: sem equivalente, sem termo, com a STR1 e
  o registro idênticos

#### Scenario: Hífen dentro de termo
- **WHEN** a lista traz o elemento `ensino-aprendizagem`
- **THEN** o termo é lido como termo, e não como marcador

#### Scenario: Marcador com termo
- **WHEN** a lista `es` de `livre` de FCT2 traz o marcador e `educacional`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando FCT2, a linha e `es`

#### Scenario: Marcador na coluna nativa
- **WHEN** a lista `pt` de `descritores` de FCT3 traz o marcador
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando FCT3, a linha e `pt`

#### Scenario: Traço diferente do marcador
- **WHEN** a lista `en` de `relacionados` de FCT1 traz como único elemento um traço que
  não é uma das grafias do marcador (por exemplo `--` ou `–`)
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a lista e o marcador
  admitido, e o traço não é lido como termo

#### Scenario: Gramática exibe o marcador
- **WHEN** se executa `python3 -m rsl gramatica mostrar`
- **THEN** o contrato do protocolo mostra o marcador, com as duas grafias, e onde ele é
  admitido

## REMOVED Requirements

### Requirement: Cabeçalho da tabela de expressões conferido
**Reason**: as expressões passam a TOML; não há cabeçalho de tabela. O leitor Markdown permanece só para a prova de
equivalência da migração (design, decisão 4), sem ser fonte configurável.
**Migration**: o esquema de `[protocolo] expressoes` na gramática, conferido por
"Arquivo do protocolo fora do esquema reprova" (`arquivos-do-protocolo`).

### Requirement: Idiomas lidos do cabeçalho do quadro
**Reason**: o idioma passa a ser a chave da lista no quadro TOML. O leitor Markdown permanece só para a prova de
equivalência da migração (design, decisão 4), sem ser fonte configurável.
**Migration**: "Quadro terminológico por faceta e idioma" (`arquivos-do-protocolo`). Deixam de
existir, com o cabeçalho, a ordem das colunas e o rótulo `Termo` sem ênfase: o idioma é a
chave da lista, e não há coluna nem rótulo a conferir.

### Requirement: Notas operacionais das expressões
**Reason**: a subseção Markdown deixa de existir. O leitor Markdown permanece só para a prova de
equivalência da migração (design, decisão 4), sem ser fonte configurável.
**Migration**: campo de prosa de `[protocolo] expressoes`, em "Prosa do protocolo é texto
humano" (`arquivos-do-protocolo`).

### Requirement: Termos do quadro separados por vírgula
**Reason**: cada célula passa a lista TOML; não há separador. O leitor Markdown permanece só para a prova de
equivalência da migração (design, decisão 4), sem ser fonte configurável.
**Migration**: "Quadro terminológico por faceta e idioma" (`arquivos-do-protocolo`).

### Requirement: Quadro terminológico identificado pelo título
**Reason**: o quadro se identifica pelo campo `faceta`, sem título `QTn (FCTn)`. O leitor Markdown permanece só para a prova de
equivalência da migração (design, decisão 4), sem ser fonte configurável.
**Migration**: "Quadro terminológico por faceta e idioma" (`arquivos-do-protocolo`), que
reprova quadro ausente, repetido ou de faceta inexistente.

### Requirement: Linhas do controle terminológico pela natureza do termo
**Reason**: as linhas passam a campos `livre`, `descritores` e `relacionados`, sem rótulo
Markdown. O leitor Markdown permanece só para a prova de
equivalência da migração (design, decisão 4), sem ser fonte configurável.
**Migration**: "Quadro terminológico por faceta e idioma" (`arquivos-do-protocolo`), que
reprova linha ausente; campo desconhecido reprova pelo esquema. Deixa de existir o rótulo
sem ênfase: o campo se identifica pelo nome no esquema.
