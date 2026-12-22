## MODIFIED Requirements


### Requirement: Nenhum parâmetro fixado no código
O código de `src/` MUST NOT conter valor de parâmetro do projeto. São parâmetros:

- composição e papel das expressões;
- âncoras, recorte e limiares;
- dimensões de critério;
- instrumentos (sigla, modo, caminho, idiomas, facetas);
- bases (sigla, procedimento de busca);
- idiomas do quadro;
- caminhos e nomes dos arquivos de dados, de entrada e de saída;
- campos da planilha;
- o caminho do próprio protocolo.

Todo parâmetro SHALL vir do protocolo, do procedimento de busca da base ou do `config.toml` na raiz. O
autoteste MUST NOT ser exceção. As cópias defeituosas que ele produz SHALL ser geradas a
partir da estrutura lida do protocolo corrente (por exemplo, "a última semente lida" ou "a
primeira base da tabela"), e não de literais do texto vigente.

Docstrings e mensagens MUST NOT descrever a composição, as siglas ou os valores vigentes
como se fossem do código.

#### Scenario: Busca por valor fixado
- **WHEN** se procura em `src/` por constante de parâmetro (ex.: `0.80`, `2017`,
  `"tbci"`, `"wos"`, `"pt"`, um id de semente, `"consulta_bases.json"`)
- **THEN** não há ocorrência, inclusive no autoteste

#### Scenario: Emenda legítima não quebra o autoteste
- **WHEN** o protocolo ganha uma semente nova, troca a sigla de uma base de forma coerente
  com os procedimentos de busca, ou `config.toml` altera `padroes.sensibilidade` dentro do
  válido
- **THEN** `protocolo validar` passa, e `projeto validar --autoteste` executa os mesmos grupos de casos, sem caso
  "mutação não aplicada"


### Requirement: Conferência verifica coerência interna
`protocolo validar` SHALL reprovar contradições internas: termo de STR ausente das linhas do QT que
compõem a STR da faceta (regra de `geracao-das-strings`); STR diferente da STR esperada
calculada do quadro ("STR é a união do quadro da faceta", em `geracao-das-strings`); termo do
quadro em mais de uma faceta; expressão sem as âncoras; complementar não contida na geral;
semente sem base ou com base fora da tabela de bases; dimensão de critério em uso não declarada
no protocolo. Os parâmetros de qualidade são validados na leitura da tabela "Parâmetros de
qualidade da busca" e, no padrão, na leitura de `config.toml`, não na coerência do protocolo.

#### Scenario: Termo da string fora do quadro
- **WHEN** uma STR contém um termo que não consta das linhas do QT que compõem a STR da sua
  faceta
- **THEN** `protocolo validar` reprova, nomeando a faceta e o termo

#### Scenario: STR divergente da gerada
- **WHEN** o quadro da faceta das práticas do processo de ensino-aprendizagem deixou de ter
  `practice` e a string dessa faceta ainda o contém, ou o quadro ganhou um termo que a string
  não tem
- **THEN** `protocolo validar` reprova, nomeando a faceta, os termos a mais e a menos,
  `termos validar --gravar` como correção normal e `expressoes gerar` para o detalhe

#### Scenario: Subsumido presente na STR
- **WHEN** a string da faceta dos artefatos de representação e organização do conhecimento
  contém `"ontology"` e `"domain ontology"`
- **THEN** `protocolo validar` reprova essa string como divergente da gerada, nomeando
  `domain ontology` como subsumido por `ontology`

#### Scenario: Termo em duas facetas do quadro
- **WHEN** `nível de ensino` consta dos quadros das facetas do domínio educacional e dos
  fatores situacionais
- **THEN** `protocolo validar` reprova, nomeando o termo e as duas facetas

#### Scenario: Mesma forma em idiomas da mesma faceta
- **WHEN** `contexto de uso` consta das colunas pt e es do quadro da faceta dos fatores
  situacionais
- **THEN** `protocolo validar` não reprova por atribuição única

#### Scenario: Dimensão de critério com grafia do protocolo
- **WHEN** a lista de dimensões em uso tem "Idioma" e o protocolo declara o critério de
  idioma com "Idioma"
- **THEN** `protocolo validar` não reprova por dimensão de critério

#### Scenario: Distribuição das sementes não é declarada em prosa
- **WHEN** o conjunto-semente está só no arquivo de sementes, sem parágrafo de incidências
  no protocolo
- **THEN** `protocolo validar` não reprova por distribuição; a distribuição por base é calculada do
  campo `bases` do arquivo e exibida


### Requirement: Composição das expressões na forma estrita
A coluna "Expressão" da tabela de expressões SHALL ser lida na forma estrita
`STRn AND STRn AND (STRn OR STRn)`: `AND` em maiúsculas é a única conjunção e `OR`, em
maiúsculas, só aparece dentro de parênteses. Qualquer outra forma MUST reprovar a leitura
com mensagem que nomeie a expressão.

#### Scenario: Forma estrita
- **WHEN** a expressão é a conjunção de duas strings de faceta e a disjunção de outras duas
  entre parênteses
- **THEN** a composição lida tem três grupos, os dois primeiros unitários e o terceiro com as
  duas strings em disjunção

#### Scenario: Conjunção fora da forma estrita
- **WHEN** a expressão usa `+` ou `and` como conjunção
- **THEN** a leitura reprova nomeando a expressão e a forma esperada


### Requirement: Bases lidas da tabela do protocolo
As bases SHALL ser lidas da tabela "Bases de dados": identificador `BDn`, sigla e nome. Sigla
e identificador MUST ser únicos. A pasta de cada base SHALL ser localizada pela sigla, no
padrão `[execucao] buscas` do `config.toml` (`pasta-de-busca-por-base`). Pasta ou arquivo
editável inexistente MUST reprovar, nomeando a base e o caminho. O procedimento de busca
gerado SHALL ser gravado como `procedimento.md` na pasta da base. A ausência do procedimento
gerado MUST reprovar `buscas validar` só naquela base, com `buscas gerar --base <base> --gravar` como correção, e MUST NOT impedir a leitura da fonte.

#### Scenario: Procedimento de busca da sigla não existe
- **WHEN** `[execucao] buscas` contém `{sigla}` e não existe a pasta `eric` de `[execucao] buscas`
- **THEN** a leitura reprova, nomeando o id da base ERIC, a sigla `eric` e o caminho procurado

#### Scenario: Procedimento ainda não gerado
- **WHEN** a fonte da ERIC existe e o `procedimento.md` da pasta `eric` de `[execucao] buscas` não existe
- **THEN** `buscas validar` reprova só a ERIC, indicando `buscas gerar --base eric --gravar`

#### Scenario: Padrão sem a sigla
- **WHEN** `[execucao] buscas` não contém `{sigla}`
- **THEN** o script termina com erro de configuração que nomeia a chave

#### Scenario: Sigla repetida
- **WHEN** duas linhas da tabela têm a sigla `eric`
- **THEN** a leitura reprova, nomeando a sigla


### Requirement: Critério de elegibilidade tem justificativa

Todo critério da tabela de critérios de elegibilidade SHALL ter a coluna "Justificativa"
preenchida. Célula vazia, ou só com espaço ou traço, MUST reprovar `protocolo validar --criterios`, nomeando o
ID do critério.

#### Scenario: Critério sem justificativa

- **WHEN** a linha de um critério de adequação temática tem a coluna "Justificativa" vazia
- **THEN** `protocolo validar --criterios` reprova, nomeando o id desse critério

#### Scenario: Todos os critérios justificados

- **WHEN** todas as linhas da tabela de critérios têm justificativa
- **THEN** essa dimensão não reprova

#### Scenario: Justificativa reduzida a traço

- **WHEN** a justificativa de um critério é `-`
- **THEN** `protocolo validar --criterios` reprova, nomeando o critério


### Requirement: Facetas lidas da tabela
As facetas SHALL ser lidas da tabela "Facetas da questão de revisão" de `[protocolo] questoes`,
uma entrada por faceta com identificador, nome e âncora obrigatória. O identificador SHALL ter
a forma `FCTn`, em sequência a partir da primeira faceta, e o nome MUST NOT ser vazio. A âncora
obrigatória SHALL ser booleana, sem grafia nem caixa a conferir. As âncoras são as facetas marcadas verdadeiras, na ordem do
arquivo. Hífen dentro do nome pertence ao nome.

#### Scenario: Protocolo atual
- **WHEN** o arquivo marca as facetas dos artefatos e do domínio educacional como âncora, e
  as das práticas e dos fatores situacionais como não âncora
- **THEN** as âncoras lidas são as duas primeiras facetas, e `projeto mostrar --configuracao`
  as exibe com origem no protocolo

#### Scenario: Nome com hífen
- **WHEN** o nome da faceta das práticas do processo de ensino-aprendizagem é "Práticas do
  processo de ensino-aprendizagem"
- **THEN** o nome lido é o texto inteiro do campo


### Requirement: Tabela de facetas fora da forma reprova
Valor de âncora que não é booleano, nome vazio, identificador fora da forma ou fora de
sequência e tabela sem nenhuma âncora MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a
faceta ou a tabela.

#### Scenario: Âncora fora do domínio
- **WHEN** o campo `ancora` da faceta do domínio educacional traz `"Talvez"`, e não um booleano
- **THEN** a leitura reprova, nomeando essa faceta e `[protocolo] questoes`

#### Scenario: Nenhuma âncora
- **WHEN** todas as facetas têm `ancora = false`
- **THEN** a leitura reprova, nomeando a tabela de facetas


### Requirement: Célula vazia admitida no controle terminológico
Uma célula de idioma de qualquer linha do QT MAY estar vazia. A conferência MUST NOT
reprovar a célula vazia: sem decisão de validação, as linhas de descritores e de sinônimos ou
relacionados ficam vazias, e essa é a classificação correta. A célula vazia de outro idioma,
numa linha em que a língua nativa tem termo, é pendência de `termos validar`
("Completude de idiomas na etapa 1", em `validacao-terminologica`), e não reprovação.

#### Scenario: Linha de descritores vazia
- **WHEN** nenhuma célula da linha "Descritores correspondentes" do quadro da faceta do domínio educacional tem termo
- **THEN** `protocolo validar` não reprova por célula vazia

#### Scenario: Célula vazia com termo na língua nativa
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do quadro da faceta dos artefatos de representação e organização do conhecimento está vazia e a de `pt`
  tem termo
- **THEN** `protocolo validar` não reprova por célula vazia


### Requirement: Termo em uma única linha do QT
O mesmo termo, comparado na forma normalizada, MUST NOT constar mais de uma vez da mesma
célula nem de mais de uma linha do mesmo QT no mesmo idioma. A mesma forma MUST NOT constar
também de mais de um idioma do mesmo QT, comparada com o acento preservado. A duplicata MUST
reprovar em `protocolo validar`, nomeando a faceta, o idioma ou os idiomas, o termo e a célula ou as
células. A definição de duplicata e a precedência da remoção são as dos requisitos "Duplicata
no QT" e "Precedência e remoção da duplicata", de `validacao-terminologica`; `protocolo validar` só
reprova, sem escolher sobrevivente.

#### Scenario: Termo livre e descritor ao mesmo tempo
- **WHEN** `ontology` consta das linhas "Termo livre" e "Descritores correspondentes" do
  quadro da faceta dos artefatos de representação e organização do conhecimento, em `en`
- **THEN** `protocolo validar` reprova, nomeando essa faceta, `en`, `ontology` e as duas linhas

#### Scenario: Termo repetido na mesma célula
- **WHEN** a lista `livre` da faceta dos artefatos de representação e organização do
  conhecimento em `pt` traz `ontologia` e `Ontologia`
- **THEN** `protocolo validar` reprova, nomeando essa faceta, `pt`, `ontologia` e a linha
  "Termo livre"

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `educacional` consta da linha "Termo livre" do quadro da faceta do domínio
  educacional em `pt` e em `es`
- **THEN** `protocolo validar` reprova, nomeando esse quadro, `educacional` e as duas células

#### Scenario: Mesma forma em linhas diferentes entre idiomas
- **WHEN** `ambiente educacional` está em "Termo livre" no `pt` e em "Descritores
  correspondentes" no `es` do quadro da faceta dos fatores situacionais
- **THEN** `protocolo validar` reprova, nomeando esse quadro, a forma e as duas células

#### Scenario: Acento distingue a forma
- **WHEN** `taxonomia` está no `pt` e `taxonomía` no `es` do mesmo quadro
- **THEN** `protocolo validar` não reprova por duplicata


### Requirement: Linha do termo confere com a validação terminológica
`protocolo validar` SHALL calcular a linha esperada de cada termo pela regra de
`validacao-terminologica` ("Linha do termo resulta da decisão do ReT"). A reprovação MUST
incidir só sobre "Descritores correspondentes": termo nessa linha sem decisão de descritor
reprova, e descritor decidido fora dela também, nomeando faceta, idioma, termo, linha atual e
esperada. Para "Termo livre" e "Termos sinônimos ou relacionados", a divergência entre a linha
e a decisão SHALL ser relatada, sem reprovar, salvo o termo só com sugestões, que MUST NOT ser
relatado. Planilha ausente MUST NOT reprovar o termo em "Termo livre".

#### Scenario: Descritor sem decisão
- **WHEN** a planilha de validação não existe e `ontology` está na linha "Descritores
  correspondentes" do quadro da faceta dos artefatos de representação e organização do conhecimento
- **THEN** `protocolo validar` reprova, dizendo que não há decisão de descritor para o termo

#### Scenario: Planilha ausente com todos os termos livres
- **WHEN** a planilha de validação não existe e todo termo está em "Termo livre"
- **THEN** `protocolo validar` não reprova pela classificação, e `projeto mostrar --pendencias` relata a
  validação pendente

#### Scenario: Descritor decidido e ainda em termo livre
- **WHEN** a planilha registra `decisao_ReT = descritor` para `ontology` na faceta dos
  artefatos de representação e organização do conhecimento, em `en`, na UNESCO, e o termo
  está em "Termo livre"
- **THEN** `protocolo validar` reprova, dizendo que a linha esperada é "Descritores correspondentes"

#### Scenario: Sinônimo de prática de busca sem decisão
- **WHEN** `atividade de ensino` está em "Termos sinônimos ou relacionados" do quadro da faceta das práticas do processo de ensino-aprendizagem em `pt`, com
  recomendação de instrumento e sem aceite
- **THEN** `protocolo validar` não reprova pela classificação, e o relato diz que a posição é
  editorial

#### Scenario: Sugestão em termos relacionados
- **WHEN** `contexto educacional` está em "Termos sinônimos ou relacionados" do quadro da faceta dos fatores situacionais em `pt` e só
  tem sugestões, com ou sem aceite
- **THEN** `protocolo validar` não reprova nem relata o termo pela classificação

#### Scenario: Equivalente decidido e ainda em termo livre
- **WHEN** a planilha registra `decisao_ReT = sinônimo ou relacionado` para `thesauri` e o
  termo está em "Termo livre" do quadro da faceta dos artefatos de representação e organização do conhecimento em `en`
- **THEN** `protocolo validar` não reprova pela classificação, e o relato nomeia a decisão e a linha

#### Scenario: Planilha ilegível
- **WHEN** a planilha de validação existe e não pode ser lida
- **THEN** `protocolo validar` termina com DADOS, e a planilha não é tratada como ausente


### Requirement: Conferência estrutural entre idiomas do quadro
`protocolo validar --termos` SHALL relatar, sem reprovar, por faceta e idioma, a contagem de termos
em cada linha, de células vazias e de células com o marcador "sem equivalente". A mesma forma
em idiomas diferentes do mesmo QT SHALL ser tratada como duplicata pelo requisito "Termo em
uma única linha do QT", e não por este relato. A conferência é lexical: MUST NOT parear
formas diferentes que designem o mesmo conceito, e a saída MUST declarar esse limite.

#### Scenario: Mesma forma em linhas diferentes
- **WHEN** `ambiente educacional` está em "Termo livre" no pt e em "Descritores
  correspondentes" no es do quadro da faceta dos fatores situacionais
- **THEN** `protocolo validar` reprova pelo requisito de duplicata, e o relato estrutural não a
  conta como forma entre idiomas

#### Scenario: Formas diferentes do mesmo conceito
- **WHEN** `fatores de rendimento escolar` (pt) e `educational environment` (en) designam
  conceitos diferentes
- **THEN** o relatório não os pareia, e a saída diz que a conferência é lexical

#### Scenario: Contagem por faceta e idioma
- **WHEN** a faceta das práticas do processo de ensino-aprendizagem em `pt` tem 15 termos em
  "Termo livre", 1 em "Descritores correspondentes" e a célula de "Termos sinônimos ou
  relacionados" vazia
- **THEN** o relatório traz as duas contagens e a célula vazia

#### Scenario: Acento distingue a forma entre idiomas
- **WHEN** `taxonomia` está em "Descritores correspondentes" no pt e `taxonomía` em "Termo
  livre" no es do quadro da faceta dos artefatos de representação e organização do conhecimento
- **THEN** o relatório não os pareia

#### Scenario: Célula com o marcador
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do quadro da faceta dos fatores situacionais traz só o marcador
  "sem equivalente"
- **THEN** o relatório a conta como célula sem equivalente, e não como vazia nem como termo


### Requirement: Conjunto-semente lido do arquivo mínimo de sementes
O conjunto-semente SHALL ser lido do arquivo TOML de `[protocolo] sementes`, uma tabela
`[[sementes]]` por estudo, com o esquema mínimo da gramática: `id`, `doi`,
`referencia_curta` e `bases`, obrigatórios, e `alinhamento_facetas`, `verificacao` e `nota`,
opcionais. Os dados bibliográficos, o resumo e as palavras-chave SHALL vir da leitura das
sementes do Zotero — viva por padrão, ou do instantâneo com `--copia` —, e o arquivo de
sementes MUST NOT guardá-los.

#### Scenario: Arquivo atual
- **WHEN** o arquivo de sementes tem todas as sementes, em sequência, com os campos do
  esquema mínimo, e a leitura das sementes tem um item para cada DOI
- **THEN** a leitura aprova, e a distribuição por base exibida por `projeto mostrar --configuracao` é
  calculada do campo `bases`

#### Scenario: Título vindo do Zotero
- **WHEN** o título do item do Zotero de uma semente contém um ponto seguido de maiúscula
- **THEN** o título lido é o campo inteiro do item

#### Scenario: Distribuição calculada
- **WHEN** o arquivo é lido
- **THEN** a contagem por base, as incidências e as sementes em mais de uma base são
  calculadas do campo `bases`


### Requirement: Arquivo mínimo de sementes fora do esquema reprova
Arquivo de sementes ausente MUST terminar com CONFIGURACAO, nomeando a chave e o caminho.
MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a semente e o campo: TOML inválido; campo
obrigatório ausente ou de tipo errado; campo desconhecido; `id` fora da forma `SEn`,
repetido ou fora da sequência a partir do primeiro id; `doi` ausente, fora da forma `10.x/…` ou
repetido; base fora da tabela de bases, com outra grafia ou repetida; chave de
`alinhamento_facetas` fora da tabela de facetas, ou com frase vazia.

#### Scenario: Lacuna na numeração
- **WHEN** o arquivo salta da segunda para a quarta semente, sem a terceira
- **THEN** a leitura reprova, nomeando a semente fora de sequência e o `id` esperado, o da
  terceira

#### Scenario: Sigla com outra grafia
- **WHEN** uma semente cita a base `WoS` e a tabela de bases declara `wos`
- **THEN** a leitura reprova, nomeando a semente e a sigla

#### Scenario: Faceta inexistente no alinhamento
- **WHEN** uma semente traz `alinhamento_facetas` com uma faceta fora da tabela, que vai até
  a faceta dos fatores situacionais
- **THEN** a leitura reprova, nomeando a semente e a faceta

#### Scenario: Frase de alinhamento vazia
- **WHEN** uma semente traz `alinhamento_facetas` com uma faceta da tabela e frase vazia
- **THEN** a leitura reprova, nomeando a semente e a faceta

#### Scenario: Semente sem DOI
- **WHEN** uma semente não traz `doi`
- **THEN** a leitura reprova, nomeando a semente e o campo `doi`

#### Scenario: Campo desconhecido
- **WHEN** uma semente traz o campo `titlo`
- **THEN** a leitura reprova, nomeando a semente e o campo

#### Scenario: Arquivo ausente
- **WHEN** `[protocolo] sementes` aponta um arquivo que não existe
- **THEN** o subcomando termina com CONFIGURACAO, nomeando a chave e o caminho, e nenhuma
  semente é presumida


### Requirement: Pendência de semente relatada, sem reprovar
`projeto mostrar --pendencias` SHALL relatar, nomeando a semente, sem reprovar a leitura:

- `alinhamento_facetas` vazio ou ausente;
- alinhamento sem nenhuma faceta marcada `Sim` em "Âncora obrigatória", enquanto o
  pesquisador não decide a regra; com o alinhamento vazio, só "alinhamento a informar";
- item do Zotero sem resumo ou sem palavras-chave no item lido das sementes;
- semente sem registro na OpenAlex, quando o cache das respostas tem resultado da OpenAlex.

#### Scenario: Alinhamento a informar
- **WHEN** uma semente não traz `alinhamento_facetas`
- **THEN** a leitura aprova, e `projeto mostrar --pendencias` relata a semente com alinhamento
  a informar

#### Scenario: Validação sem âncora
- **WHEN** uma semente traz `alinhamento_facetas` só com a faceta das práticas do processo de
  ensino-aprendizagem, e as âncoras são as facetas dos artefatos e do domínio educacional
- **THEN** a leitura aprova, e `projeto mostrar --pendencias` relata a semente sem faceta
  âncora

#### Scenario: Validação sem alinhamento
- **WHEN** uma semente não traz `alinhamento_facetas`
- **THEN** `projeto mostrar --pendencias` relata a semente com alinhamento a informar, e não
  relata a semente sem faceta âncora

#### Scenario: Resumo ausente
- **WHEN** o item do Zotero de uma semente não tem resumo no item lido das sementes
- **THEN** a leitura aprova, e `projeto mostrar --pendencias` relata a semente com resumo
  ausente

#### Scenario: Sem cache das respostas
- **WHEN** o cache das respostas da OpenAlex não existe
- **THEN** a leitura aprova, e `projeto mostrar --pendencias` não relata semente sem registro na OpenAlex


### Requirement: Semente casada com o item do Zotero pelo DOI
A leitura SHALL casar cada semente com o item lido das sementes que tem o mesmo DOI,
comparado em caixa baixa e sem prefixo de URL. DOI do arquivo de sementes sem item, ou com
mais de um item, MUST reprovar com DADOS, nomeando a semente e o DOI. Item lido cujo DOI não
está no arquivo de sementes SHALL ser relatado, sem reprovar.

#### Scenario: DOI sem item
- **WHEN** uma semente tem um DOI que nenhum item lido traz
- **THEN** a leitura reprova com DADOS, nomeando a semente, o DOI e `sementes sincronizar
  --gravar`

#### Scenario: Item a mais na coleção
- **WHEN** a leitura traz o item de DOI `10.5220/0012471400003645`, que nenhuma semente cita
- **THEN** a leitura aprova, e `projeto mostrar --pendencias` relata o item como fora do arquivo de
  sementes

#### Scenario: DOI com caixa ou prefixo diferente
- **WHEN** o arquivo traz `10.1111/EXSY.12246` e o item traz `https://doi.org/10.1111/exsy.12246`
- **THEN** a semente casa com o item


### Requirement: Alinhamento das facetas por frase
`alinhamento_facetas` SHALL ser uma tabela TOML cujas chaves são `FCTn` da tabela de facetas
do protocolo e cujos valores são frases curtas, não vazias, que explicam por que a semente
se alinha à faceta. Faceta ausente da tabela significa semente não alinhada a ela.

#### Scenario: Alinhamento lido
- **WHEN** a semente traz `alinhamento_facetas` com uma frase para a faceta dos artefatos de
  representação e organização do conhecimento e outra para a faceta do domínio educacional
- **THEN** a leitura aprova, e a semente fica alinhada às duas facetas, com as duas frases

#### Scenario: Forma de lista recusada
- **WHEN** a semente traz `alinhamento_facetas` como lista de ids em vez de tabela
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a semente e o campo


### Requirement: Marcador sem equivalente na célula do QT
A gramática SHALL declarar o marcador "sem equivalente", com duas grafias (`—` e `-`), que só
pode ocupar sozinho a lista de um idioma diferente do nativo. O marcador MUST NOT ser lido como termo: não entra no quadro da
faceta, na STR, no registro da validação, na padronização nem na conferência de repetição.
Marcador ao lado de termo, ou na coluna nativa, MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando
o QT, a linha e o idioma.

#### Scenario: Marcador sozinho
- **WHEN** a lista `en` de `relacionados` do quadro da faceta dos artefatos de representação e
  organização do conhecimento traz só o marcador
- **THEN** a leitura aceita a lista, o quadro dessa faceta em `en` não ganha termo, e a string
  dessa faceta e o registro ficam como sem a célula

#### Scenario: Hífen sozinho
- **WHEN** a lista `en` de `relacionados` do quadro da faceta dos artefatos de representação e
  organização do conhecimento traz só `-`
- **THEN** a leitura a trata como a lista com `—`: sem equivalente, sem termo, com a string
  dessa faceta e o registro idênticos

#### Scenario: Hífen dentro de termo
- **WHEN** a lista traz o elemento `ensino-aprendizagem`
- **THEN** o termo é lido como termo, e não como marcador

#### Scenario: Marcador com termo
- **WHEN** a lista `es` de `livre` do quadro da faceta do domínio educacional traz o marcador
  e `educacional`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando essa faceta, a linha e `es`

#### Scenario: Marcador na coluna nativa
- **WHEN** a lista `pt` de `descritores` do quadro da faceta das práticas do processo de
  ensino-aprendizagem traz o marcador
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando essa faceta, a linha e `pt`

#### Scenario: Traço diferente do marcador
- **WHEN** a lista `en` de `relacionados` do quadro da faceta dos artefatos de representação e
  organização do conhecimento traz como único elemento um traço que não é uma das grafias do
  marcador (por exemplo `--` ou `–`)
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a lista e o marcador
  admitido, e o traço não é lido como termo

#### Scenario: Gramática exibe o marcador
- **WHEN** se executa `python3 -m rsl projeto mostrar --gramatica`
- **THEN** o contrato do protocolo mostra o marcador, com as duas grafias, e onde ele é
  admitido


### Requirement: Escada e regra lidas do protocolo
A leitura SHALL validar a escada: degraus únicos, classe coerente com o prefixo (`R`
revocação, `P` precisão), numeração sem lacuna por classe e categoria de sintaxe no domínio.
A regra de decisão SHALL citar `limiar_recuperacao_sementes` e `capacidade_filtragem` pelo nome,
sem percentual nem número de registros. Violação MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando
a tabela ou a regra. A escada lida SHALL ser a única fonte dos degraus que as variantes citam.

#### Scenario: Degrau com prefixo trocado
- **WHEN** a escada traz um degrau de precisão com classe `revocação`
- **THEN** a leitura reprova, nomeando o degrau e a classe

#### Scenario: Valor repetido na regra
- **WHEN** a regra de decisão diz "volume acima de 2000 registros"
- **THEN** a leitura reprova, nomeando a regra e a linha `capacidade_filtragem` da tabela

#### Scenario: Regra sem o nome do parâmetro
- **WHEN** a regra de decisão não cita `capacidade_filtragem`
- **THEN** a leitura reprova, nomeando a regra e o parâmetro que falta


### Requirement: Orientação ao fim de cada bloco da conferência
A saída textual de `protocolo validar` e a de `buscas validar` SHALL terminar cada bloco
(RELATOS e PROBLEMAS) com uma orientação de procedimento. A do bloco PROBLEMAS SHALL ser o bloco
`AÇÕES CORRETIVAS` (`interface-de-comando`), que o segue, sem repetição no próprio bloco. Para cada tipo de achado presente no
bloco, a orientação SHALL dizer o arquivo a ajustar e o comando a executar em seguida, uma vez
por tipo e não por ocorrência, na ordem em que os tipos aparecem no bloco. O achado que não
tem ação, por ser só medida, MUST NOT ganhar orientação. Bloco sem achado não traz orientação.
A orientação MUST NOT alterar o código de saída.

Ao menos estes tipos SHALL ter orientação:
- divergência de classificação: a linha no quadro do protocolo ou a decisão no registro, e
  `termos validar --gravar`;
- exceção de flexão órfã: retirar a entrada de `[protocolo] termos` ou devolver o termo a uma
  STR ou lista de base;
- termo da STR fora das strings de uma base: a tabela do termo no arquivo de termos
  (`[protocolo] termos`), com as duas saídas, incluir a base e a seleção em `subconjuntos` ou
  declarar a base em `reducao`, e `buscas gerar --base <sigla> --gravar`;
- procedimento diferente da geração: a fonte da base e `buscas gerar --base <sigla> --gravar`;
- sondagem de sintaxe sem elemento: o arquivo de sondagens da base, com as duas saídas, listar
  em `elementos` o que a sondagem apura ou declarar `apura = "retorno"`, e `buscas validar`.

#### Scenario: Orientação de órfãs
- **WHEN** o bloco RELATOS traz três exceções de flexão órfãs
- **THEN** o bloco termina com uma só orientação para elas, que nomeia `[protocolo] termos`

#### Scenario: Orientação de termo fora da lista
- **WHEN** o bloco PROBLEMAS traz `eric: FCTn: 'language instruction' …`
- **THEN** o bloco `AÇÕES CORRETIVAS`, logo depois dele, traz uma só vez a orientação que nomeia
  a tabela do termo em `[protocolo] termos`, as duas saídas (`subconjuntos` e `reducao`) e `buscas gerar --base eric --gravar`

#### Scenario: Medida sem orientação
- **WHEN** o bloco RELATOS traz só a cobertura por faceta e a contagem por idioma
- **THEN** o bloco não traz orientação

#### Scenario: Orientação no bloco RELATOS de buscas validar
- **WHEN** `buscas validar` relata uma sondagem de sintaxe sem elemento na ERIC
- **THEN** o bloco RELATOS termina com a orientação que nomeia o arquivo de sondagens da ERIC,
  `elementos` e `apura = "retorno"`, e o código de saída é o mesmo sem a orientação


### Requirement: Autoteste prova a reprovação do controle terminológico
`projeto validar --autoteste` SHALL injetar, numa cópia em memória, cada defeito de forma e de
coerência do controle terminológico: título fora da forma, número divergente, duas facetas,
primeira célula do cabeçalho fora da forma, rótulo desconhecido, termo em duas
linhas, termo repetido entre idiomas, termo fora da linha esperada com e sem planilha, termo
de "Termos sinônimos ou relacionados" ausente da STR. Defeito não reprovado, ou reprovado com
outro código, MUST fazer o autoteste falhar.

#### Scenario: Conferência cruzada que não reprova
- **WHEN** o autoteste move, numa cópia, um termo sem decisão para "Descritores
  correspondentes" e `protocolo validar` não reprova
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito

#### Scenario: Duplicata entre idiomas não reprovada
- **WHEN** o autoteste põe a mesma forma em dois idiomas do mesmo QT numa cópia e `protocolo validar`
  não reprova
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito

#### Scenario: Forma fora da gramática ignorada
- **WHEN** o autoteste troca, numa cópia, um título QT por cabeçalho fora da gramática e a
  leitura não sai com PROTOCOLO_ILEGIVEL
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito e o código obtido

#### Scenario: Sinônimo ausente da STR
- **WHEN** o autoteste retira da cópia a string da faceta dos artefatos de representação e
  organização do conhecimento um termo que está na linha "Termos sinônimos ou relacionados" do
  quadro dessa faceta e `protocolo validar --expressoes` não reprova
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito


### Requirement: Sem mínimo de termos na STR
`protocolo validar` MUST NOT reprovar uma STR pelo número de termos: o tamanho da STR resulta do
controle terminológico.

#### Scenario: STR curta
- **WHEN** a string de uma faceta tem poucos termos e é igual à string gerada
- **THEN** `protocolo validar` não reprova a string

#### Scenario: Chave fora do esquema de [conferencia]
- **WHEN** `config.toml` traz, em `[conferencia]`, chave que o esquema não declara
- **THEN** a configuração reprova com CONFIGURACAO, nomeando a chave como desconhecida
