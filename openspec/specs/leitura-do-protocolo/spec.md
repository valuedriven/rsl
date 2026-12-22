# leitura-do-protocolo Specification

## Purpose

Ler o protocolo de estratégia de pesquisa como fonte única de verdade, com valores padrão num
arquivo de configuração que o protocolo sobrescreve, e conferir a coerência interna do
documento sem fixar valores esperados no código.

## Requirements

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

### Requirement: Protocolo sobrescreve o padrão da configuração
`config.toml` SHALL conter valor padrão para todo parâmetro **não estrutural**. Quando o
protocolo declara o parâmetro, o valor do protocolo SHALL prevalecer; quando não declara,
vale o padrão. Parâmetro estrutural não tem padrão (ver "Parâmetros estruturais só do
protocolo"). O padrão de um parâmetro de qualidade SHALL ser validado no mesmo domínio da
tabela, mesmo quando o protocolo o declara: fração entre 0 e 1; na faixa de sensibilidade,
`0 ≤ inferior < superior ≤ 1`; na capacidade de triagem, inteiro positivo. Padrão fora do
domínio MUST terminar com CONFIGURACAO, nomeando a chave.

#### Scenario: Protocolo declara o parâmetro
- **WHEN** a tabela "Parâmetros de qualidade da busca" declara o limiar de recuperação das sementes 80% e
  `config.toml` traz outro padrão
- **THEN** o leitor usa 80%

#### Scenario: Protocolo não declara o parâmetro
- **WHEN** o protocolo não declara o limiar de divergência da fidelidade
- **THEN** o leitor usa o padrão de `config.toml`

#### Scenario: Declaração ilegível não cai no padrão
- **WHEN** o protocolo tem o trecho do parâmetro mas o valor não é legível
- **THEN** a conferência reprova, nomeando o parâmetro, sem usar o padrão

#### Scenario: Configuração ausente ou incompleta
- **WHEN** `config.toml` não existe, não é TOML válido ou não tem um parâmetro não estrutural
- **THEN** o script termina com erro que nomeia o arquivo e o parâmetro

#### Scenario: Faixa inválida na configuração
- **WHEN** `config.toml` traz `padroes.sensibilidade = [0.15, 0.05]`
- **THEN** o subcomando termina com CONFIGURACAO, nomeando `padroes.sensibilidade` e dizendo
  que o inferior deve ser menor que o superior

#### Scenario: Faixa fora do intervalo 0–1
- **WHEN** `config.toml` traz `padroes.sensibilidade = [0.05, 1.5]`
- **THEN** o subcomando termina com CONFIGURACAO, nomeando `padroes.sensibilidade` e o
  intervalo 0–1

#### Scenario: Padrão inválido com o protocolo declarando o parâmetro
- **WHEN** a tabela declara a fração cega máxima e `config.toml` traz `padroes.fracao_cega = 1.2`
- **THEN** o subcomando termina com CONFIGURACAO, nomeando `padroes.fracao_cega`

#### Scenario: Capacidade inválida na configuração
- **WHEN** `config.toml` traz `padroes.capacidade_filtragem = 0` ou `padroes.capacidade_filtragem = 0.5`
- **THEN** o subcomando termina com CONFIGURACAO, nomeando `padroes.capacidade_filtragem` e a
  forma exigida, inteiro positivo

#### Scenario: Configuração sem a capacidade
- **WHEN** `config.toml` não traz `padroes.capacidade_filtragem`
- **THEN** o script termina com erro que nomeia o arquivo e `padroes.capacidade_filtragem`

### Requirement: Arquivo do protocolo é parametrizado
O caminho de cada arquivo do protocolo de busca SHALL vir de `config.toml`, pelas chaves de
`[protocolo]` declaradas em `arquivos-do-protocolo`. Por localizarem o protocolo, esses
parâmetros MUST NOT ser sobrescritos pelo protocolo. O caminho do próprio `config.toml` é o
único fixado: a raiz do projeto.

#### Scenario: Outro arquivo de protocolo
- **WHEN** `config.toml` aponta `[protocolo] expressoes` para outro arquivo
- **THEN** todos os subcomandos leem as expressões desse arquivo, e `projeto mostrar --configuracao`
  exibe o caminho em uso

#### Scenario: Protocolo inexistente
- **WHEN** o caminho configurado de um arquivo do protocolo não existe
- **THEN** o subcomando termina com o código CONFIGURACAO e com erro que nomeia o caminho
  e a chave do `config.toml`

### Requirement: Origem de cada parâmetro é visível
`projeto mostrar --configuracao` SHALL exibir, para cada parâmetro, o valor em uso e a sua origem (protocolo,
procedimento de busca da base ou padrão da configuração).

#### Scenario: Parâmetro vindo do padrão
- **WHEN** o limiar de divergência vem de `config.toml`
- **THEN** `projeto mostrar --configuracao` o exibe com origem "padrão (config.toml)"

#### Scenario: Parâmetro estrutural
- **WHEN** `projeto mostrar --configuracao` exibe a composição das expressões, os instrumentos, as bases ou os
  idiomas
- **THEN** a origem exibida é sempre o protocolo, e a forma de execução de cada base tem
  origem no procedimento de busca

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

### Requirement: Autoteste prova que cada conferência reprova
`projeto validar --autoteste` SHALL injetar, numa cópia em memória, ao menos um defeito por:

- conferência de coerência;
- regra de precedência;
- parâmetro estrutural, ausente e com valor inválido;
- elemento exigido da gramática do protocolo.

Cada defeito SHALL ser reprovado com o código esperado: REPROVADO para coerência,
PROTOCOLO_ILEGIVEL para forma e CONFIGURACAO para configuração. Defeito não detectado, ou
detectado com outro código, MUST fazer o autoteste falhar.

#### Scenario: Conferência que não reprova
- **WHEN** um defeito injetado não é detectado pela conferência correspondente
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito

#### Scenario: Parâmetro estrutural ausente
- **WHEN** o autoteste retira de uma cópia do protocolo a coluna `Sigla` da tabela de bases
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL; leitura que caia em valor padrão faz o
  autoteste falhar

#### Scenario: Código trocado
- **WHEN** um defeito de forma é reprovado com REPROVADO em vez de PROTOCOLO_ILEGIVEL
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito e os dois códigos

### Requirement: Somente biblioteca padrão
Os scripts SHALL executar só com a biblioteca padrão do Python 3.12 ou superior; a
configuração MUST ser lida sem pacote externo.

#### Scenario: Ambiente sem pacotes extras
- **WHEN** os scripts rodam num Python 3 limpo, sem pacotes instalados
- **THEN** a leitura de `config.toml` e todas as conferências funcionam

### Requirement: Scripts sem referência a versão do protocolo
Mensagens, comentários e nomes do código MUST NOT referir versão ou emenda específica do
protocolo; o histórico de versões vive no histórico do controle de versão.

#### Scenario: Busca por referência de versão
- **WHEN** se procura por `v1`, `v2`, `_V2` ou "emenda v2" em `src/`
- **THEN** não há ocorrência

### Requirement: Papéis das expressões expostos uma única vez
O leitor SHALL expor os papéis das expressões, calculados uma única vez a partir da classe
declarada e das âncoras lidas: âncoras, a geral e as complementares. A conferência de coerência
e a derivação MUST usar esse mesmo cálculo.

#### Scenario: Papéis do protocolo atual
- **WHEN** o protocolo atual é lido
- **THEN** a geral e as complementares são as que a classe declara, sem outro papel

### Requirement: Resumo do autoteste distingue caso não executado
O resumo do autoteste SHALL informar à parte os casos não executados e o motivo, e MUST NOT
contá-los como casos com o resultado esperado.

#### Scenario: Arquivos alimentados ausentes
- **WHEN** `projeto validar --autoteste` roda sem os arquivos alimentados das pastas versionadas
- **THEN** o resumo diz que os casos desses arquivos não foram executados e por quê, em vez
  de contá-los como zero casos aprovados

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

### Requirement: Autoteste prova a reprovação do critério sem justificativa

O autoteste SHALL esvaziar, numa cópia em memória, a justificativa de um critério e exigir
que `protocolo validar --criterios` reprove pelo motivo esperado, nomeando o critério.

#### Scenario: Defeito injetado

- **WHEN** o autoteste esvazia a justificativa de um critério na cópia
- **THEN** a conferência reprova nomeando aquele critério, e o caso conta como resultado
  esperado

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

### Requirement: Referência exibida a partir dos campos
`projeto mostrar --configuracao` SHALL exibir cada semente como referência legível, montada dos campos na ordem
autores, ano, título, veículo, volume, número, páginas e DOI, omitindo o campo vazio. A
referência exibida MUST NOT ser gravada em arquivo nem no protocolo.

#### Scenario: Campo opcional vazio
- **WHEN** uma semente não tem `paginas`
- **THEN** a referência exibida não traz marcador de páginas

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

### Requirement: Verificação declarada pelo pesquisador
`verificacao = true` SHALL significar que o pesquisador declara conferidos os dados
bibliográficos do item no Zotero, e a declaração basta, sem registro de onde e como se
conferiu. `false` ou ausente é conferência pendente. Texto ou outro tipo MUST reprovar a
leitura.

#### Scenario: Verificação como texto
- **WHEN** uma semente traz `verificacao = "CONFIRMADA"`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a semente e o campo

#### Scenario: Verificação pendente
- **WHEN** uma semente traz `verificacao = false` ou não traz o campo
- **THEN** a leitura aprova, e `projeto mostrar --pendencias` relata a verificação pendente

#### Scenario: Verificação conferida
- **WHEN** uma semente traz `verificacao = true` sem `nota`
- **THEN** `projeto mostrar --pendencias` não relata verificação pendente para ela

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

### Requirement: Autoteste prova a reprovação do esquema mínimo
O autoteste SHALL injetar numa cópia do arquivo de sementes, a partir das sementes lidas,
cada um destes defeitos e exigir PROTOCOLO_ILEGIVEL: `doi` ausente, `doi` fora da forma,
`doi` repetido, faceta do alinhamento fora da tabela, frase de alinhamento vazia, lacuna na
numeração dos `id` e campo desconhecido.

#### Scenario: DOI ausente reprova
- **WHEN** o autoteste retira o `doi` de uma semente numa cópia
- **THEN** a cópia reprova com PROTOCOLO_ILEGIVEL; se for aprovada, o autoteste falha

#### Scenario: Defeito não detectado
- **WHEN** a cópia com campo desconhecido é aprovada
- **THEN** o autoteste falha, nomeando o defeito

### Requirement: Autoteste prova a reprovação da junção com o Zotero
O autoteste SHALL injetar numa cópia da coleção o item de uma semente sem título, e retirar
dela o item de outra semente, e exigir a reprovação em cada caso.

#### Scenario: Item sem título
- **WHEN** o autoteste esvazia o título do item de uma semente numa cópia da coleção
- **THEN** a leitura reprova; se for aprovada, o autoteste falha

#### Scenario: Item retirado da cópia
- **WHEN** o autoteste retira da cópia da coleção o item de uma semente
- **THEN** a leitura reprova com DADOS; se for aprovada, o autoteste falha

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

### Requirement: Referência curta conferida contra o Zotero
`referencia_curta` SHALL ter a forma `<sobrenome> <ano>: <início do título>`, conferida
contra o item lido das sementes: o ano igual ao do item, o resto sem acento, caixa nem
pontuação. `protocolo validar --sementes` MUST reprovar a que não confere, nomeando a semente e a forma
sugerida; a leitura MUST NOT reprovar por isso.

#### Scenario: Sobrenome trocado
- **WHEN** o sobrenome da referência curta não é o do primeiro autor do item
- **THEN** `protocolo validar --sementes` reprova, nomeando a semente e a forma sugerida

#### Scenario: Ano trocado
- **WHEN** o ano da referência curta não é o do item
- **THEN** `protocolo validar --sementes` reprova, nomeando a semente e a forma sugerida

#### Scenario: Reticências finais
- **WHEN** a referência curta termina em `…` depois das primeiras palavras do título do item
- **THEN** `protocolo validar --sementes` aprova

#### Scenario: Referência curta conferida
- **WHEN** a semente traz `referencia_curta = "Alvarenga 2023: Objetos de aprendizagem organizados…"` e o item do Zotero tem Alvarenga como primeiro autor, ano 2023 e título que começa por essas palavras
- **THEN** `protocolo validar --sementes` aprova

#### Scenario: Título corrigido no Zotero
- **WHEN** o título do item mudou no Zotero e a referência curta não começa mais pelas mesmas palavras
- **THEN** `protocolo validar --sementes` reprova, nomeando a semente e a forma sugerida, e `indicadores medir --recuperacao` continua funcionando

#### Scenario: Referência curta ausente
- **WHEN** a semente não traz `referencia_curta`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a semente e o campo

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

### Requirement: Parâmetros de qualidade lidos da tabela do protocolo
O protocolo SHALL poder declarar, na tabela "Parâmetros de qualidade da busca", o limiar de
recuperação das sementes, a faixa de sensibilidade, a divergência máxima da fidelidade, a
fração cega máxima das exportações e a capacidade de triagem, uma linha por parâmetro, com a
chave da gramática, o valor e o uso. O valor declarado SHALL prevalecer sobre o padrão de
`[padroes]`; parâmetro sem linha usa o padrão. Valor ilegível ou fora do domínio MUST reprovar com
PROTOCOLO_ILEGIVEL, sem cair no padrão.

#### Scenario: Faixa declarada no protocolo
- **WHEN** a tabela declara a faixa de sensibilidade de 5% a 15% e o `config.toml` traz
  `[0.02, 0.09]`
- **THEN** a faixa em uso é 5% a 15%, e `projeto mostrar --configuracao` exibe a origem `protocolo`

#### Scenario: Parâmetro sem linha
- **WHEN** a tabela não declara a divergência máxima da fidelidade
- **THEN** o leitor usa `padroes.divergencia_fidelidade`, com origem `padrão (config.toml)`

#### Scenario: Faixa invertida
- **WHEN** a tabela declara a faixa de sensibilidade de 15% a 5%
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o parâmetro e dizendo que o
  inferior deve ser menor que o superior

#### Scenario: Parâmetro desconhecido
- **WHEN** a tabela traz a linha `limiar_precisao`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a linha e os parâmetros
  admitidos

#### Scenario: Capacidade declarada
- **WHEN** a tabela traz `capacidade_filtragem` com o valor `2000`
- **THEN** `projeto mostrar --configuracao` exibe a capacidade 2000, com origem `protocolo`

#### Scenario: Capacidade sem linha
- **WHEN** a tabela não traz `capacidade_filtragem`
- **THEN** o leitor usa `padroes.capacidade_filtragem`, e `projeto mostrar --configuracao` exibe a origem
  `padrão (config.toml)`

#### Scenario: Capacidade não inteira
- **WHEN** a tabela traz `capacidade_filtragem` com o valor `15%`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o parâmetro e a forma exigida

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

### Requirement: Autoteste prova a orientação
O autoteste SHALL provar que todo tipo de achado com ação listado em "Orientação ao fim de
cada bloco da conferência" produz a sua orientação. O autoteste SHALL falhar se um tipo novo
de achado com ação surgir sem orientação.

#### Scenario: Tipo sem orientação
- **WHEN** o autoteste declara um tipo de achado com ação sem entrada de orientação
- **THEN** o autoteste falha, nomeando o tipo

### Requirement: Autoteste parcial declarado como parcial
Quando houver caso não executado, o autoteste SHALL declarar que o resultado é parcial e
terminar com o código PARCIAL, desde que nenhum caso executado tenha falhado. Havendo
falha, o código é REPROVADO, e a mensagem informa também os casos não executados. O número
de casos não executados SHALL vir de contagem feita pelo próprio autoteste (um caso trocado
pelo aviso, ou número calculado dos dados); o bloco que deixa de rodar por retorno
antecipado SHALL ser relatado como bloco inteiro, de tamanho não contado, e MUST NOT levar
número escrito à mão.

#### Scenario: Arquivos alimentados ausentes
- **WHEN** `projeto validar --autoteste` termina sem falha e com casos não executados
- **THEN** a última mensagem diz que o autoteste é parcial, quantos casos não rodaram e por
  quê, e o código de saída é PARCIAL

#### Scenario: Falha com casos não executados
- **WHEN** um caso executado falha e há casos não executados
- **THEN** o código de saída é REPROVADO, e a mensagem informa os casos não executados

#### Scenario: Bloco não executado
- **WHEN** um grupo encerra antes dos seus casos por falta de dado de ensaio
- **THEN** o relato diz que o restante do bloco não foi executado e por quê, sem número de
  casos, e o código de saída é PARCIAL

#### Scenario: Número escrito à mão recusado
- **WHEN** um grupo chama o aviso de casos não executados com número escrito à mão como
  primeiro argumento
- **THEN** a chamada é recusada no próprio autoteste, em vez de relatar um número que não
  foi contado

### Requirement: Parâmetros estruturais lidos só do protocolo
Composição das expressões, facetas e âncoras, instrumentos, bases e idiomas do quadro SHALL
ser lidos só do protocolo, sem padrão. O conjunto-semente SHALL ser lido só do arquivo de
sementes, localizado por `[protocolo] sementes` do `config.toml`, sem padrão. Ausência ou
valor inválido MUST reprovar a leitura, nomeando tabela ou arquivo, linha ou semente e
campo.

#### Scenario: Tabela estrutural ausente
- **WHEN** o protocolo não tem a tabela "Bases de dados"
- **THEN** a leitura reprova nomeando a tabela, e nenhum valor da configuração é usado

#### Scenario: Seção fora do esquema na configuração
- **WHEN** `config.toml` traz seção que o esquema não declara
- **THEN** o script termina com erro que nomeia a seção como desconhecida

#### Scenario: Chave fora do esquema em seção declarada
- **WHEN** `config.toml` traz, em seção declarada, chave que o esquema não declara
- **THEN** o script termina com erro de configuração que nomeia a chave como desconhecida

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

### Requirement: Expressão geral declarada pela classe
O leitor SHALL ler a classe de cada expressão do campo `classe` da tabela de expressões:
`geral`, a que compõe o portfólio, ou `complementar`, a que não o compõe e serve às métricas.
O protocolo MUST declarar exatamente uma expressão geral. Nenhuma, ou mais de uma, MUST
reprovar com PROTOCOLO_ILEGIVEL, nomeando a tabela e as expressões declaradas gerais. O papel
MUST NOT ser deduzido da composição. `projeto mostrar --configuracao` SHALL exibir a geral, com
origem "protocolo (classe)".

#### Scenario: Uma geral declarada
- **WHEN** uma única expressão traz `classe = "geral"` e as demais `classe = "complementar"`
- **THEN** a leitura aprova, e a geral é a expressão declarada

#### Scenario: Duas gerais
- **WHEN** duas expressões trazem `classe = "geral"`
- **THEN** a leitura reprova, nomeando as duas

#### Scenario: Nenhuma geral
- **WHEN** todas as expressões trazem `classe = "complementar"`
- **THEN** a leitura reprova, dizendo que falta a expressão geral

#### Scenario: Classe independente da composição
- **WHEN** a expressão declarada geral tem um grupo de mais de uma STR
- **THEN** a leitura aprova, e essa expressão é a geral

### Requirement: Limiares só na tabela, nos trechos da geral
Os parâmetros de qualidade SHALL ser lidos só da tabela "Parâmetros de qualidade da busca" ou
do padrão. Os trechos do protocolo que aplicam esses parâmetros SHALL remeter à tabela sem
repetir o valor: a regra de ajuste da seção "Conjunto-semente", a coluna "Uso dos resultados"
da geral e a nota operacional da geral. Percentual nesses trechos MUST reprovar com
PROTOCOLO_ILEGIVEL, nomeando o trecho e a linha da tabela, porque seria segunda fonte do
mesmo parâmetro.

#### Scenario: Valor repetido na regra de ajuste
- **WHEN** a regra de ajuste diz "recuperação inferior a 80% na união" e a tabela declara 80%
- **THEN** a leitura reprova, nomeando a linha da regra de ajuste e a tabela

#### Scenario: Regra que remete à tabela
- **WHEN** a regra de ajuste diz "recuperação inferior ao limiar de recuperação das sementes" e a tabela
  declara 80%
- **THEN** a leitura aprova, e o limiar em uso é 80%, com origem `protocolo`

#### Scenario: Faixa repetida no uso da geral
- **WHEN** a coluna "Uso dos resultados" da geral diz "abaixo de 5%, manter"
- **THEN** a leitura reprova, nomeando a célula da geral e a linha `sensibilidade` da tabela

#### Scenario: Faixa repetida na nota da geral
- **WHEN** a nota operacional da geral traz "entre 5% e 15%, inconclusivo"
- **THEN** a leitura reprova, nomeando a nota da geral e a linha `sensibilidade` da tabela
