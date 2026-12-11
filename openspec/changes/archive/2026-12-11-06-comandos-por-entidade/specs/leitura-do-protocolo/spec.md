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
- **WHEN** se procura em `src/` por constante de parâmetro (ex.: `0.80`, `2017`, `"EB4"`,
  `"tbci"`, `"wos"`, `"pt"`, `"SE10"`, `"consulta_bases.json"`)
- **THEN** não há ocorrência, inclusive no autoteste

#### Scenario: Emenda legítima não quebra o autoteste
- **WHEN** o protocolo ganha uma semente nova, troca a sigla de uma base de forma coerente
  com os procedimentos de busca, ou `config.toml` altera `padroes.sensibilidade` dentro do
  válido
- **THEN** `protocolo validar` passa, e `projeto validar --autoteste` executa os mesmos grupos de casos, sem caso
  "mutação não aplicada"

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

### Requirement: Conferência verifica coerência interna
`--conferir` SHALL reprovar contradições internas: termo de STR ausente das linhas do QT que
compõem a STR da faceta (regra de `geracao-das-strings`); STR diferente da STR esperada
calculada do quadro ("STR é a união do quadro da faceta", em `geracao-das-strings`); termo do
quadro em mais de uma faceta; expressão sem as âncoras; executada que não seja a união das
específicas; semente sem base ou com base fora da tabela de bases; dimensão de critério em
uso não declarada no protocolo. A expressão de controle ser a conjunção das âncoras é garantida pela
identificação ("Executada e expressão de controle identificadas pela composição") e não é conferida de novo.
Os parâmetros de qualidade são validados na leitura da tabela "Parâmetros de qualidade da
busca" e, no padrão, na leitura de `config.toml`, não na coerência do protocolo.

#### Scenario: Termo da string fora do quadro
- **WHEN** uma STR contém um termo que não consta das linhas do QT que compõem a STR da sua
  faceta
- **THEN** `--conferir` reprova, nomeando a faceta e o termo

#### Scenario: STR divergente da gerada
- **WHEN** o QT3 deixou de ter `practice` e a STR3 do protocolo ainda o contém, ou o QT3
  ganhou um termo que a STR não tem
- **THEN** `--conferir` reprova, nomeando a faceta, os termos a mais e a menos,
  `termos validar --gravar` como correção normal e `expressoes gerar` para o detalhe

#### Scenario: Subsumido presente na STR
- **WHEN** a STR1 contém `"ontology"` e `"domain ontology"`
- **THEN** `--conferir` reprova a STR1 como divergente da gerada, nomeando `domain ontology`
  como subsumido por `ontology`

#### Scenario: Termo em duas facetas do quadro
- **WHEN** `nível de ensino` consta do QT2 e do QT4
- **THEN** `--conferir` reprova, nomeando o termo e as duas facetas

#### Scenario: Mesma forma em idiomas da mesma faceta
- **WHEN** `contexto de uso` consta das colunas pt e es do QT4
- **THEN** `--conferir` não reprova por atribuição única

#### Scenario: Dimensão de critério com grafia do protocolo
- **WHEN** a lista de dimensões em uso tem "Idioma" e o protocolo declara CE3 com "Idioma"
- **THEN** `--conferir` não reprova por dimensão de critério

#### Scenario: Distribuição das sementes não é declarada em prosa
- **WHEN** o conjunto-semente está só no arquivo de sementes, sem parágrafo de incidências
  no protocolo
- **THEN** `--conferir` não reprova por distribuição; a distribuição por base é calculada do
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

### Requirement: Resultado parcial do autoteste declarado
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

#### Scenario: Contagem à mão recusada
- **WHEN** um grupo chama o aviso de casos não executados no formato antigo, com o número
  como primeiro argumento
- **THEN** a chamada é recusada no próprio autoteste, em vez de relatar um número que não
  foi contado

### Requirement: Bases lidas da tabela do protocolo
As bases SHALL ser lidas da tabela "Bases de dados": identificador `BDn`, sigla e nome. Sigla
e identificador MUST ser únicos. A pasta de cada base SHALL ser localizada pela sigla, no
padrão `[execucao] buscas` do `config.toml` (`pasta-de-busca-por-base`). Pasta ou arquivo
editável inexistente MUST reprovar, nomeando a base e o caminho. O procedimento de busca
gerado SHALL ser gravado como `procedimento.md` na pasta da base. A ausência do procedimento
gerado MUST reprovar `buscas validar` só naquela base, com `buscas gerar --base <base> --gravar` como correção, e MUST NOT impedir a leitura da fonte.

#### Scenario: Procedimento de busca da sigla não existe
- **WHEN** `[execucao] buscas` contém `{sigla}` e não existe a pasta `eric` de `[execucao] buscas`
- **THEN** a leitura reprova, nomeando BD3, a sigla `eric` e o caminho procurado

#### Scenario: Procedimento ainda não gerado
- **WHEN** a fonte da ERIC existe e o `procedimento.md` da pasta `eric` de `[execucao] buscas` não existe
- **THEN** `buscas validar` reprova só a ERIC, indicando `buscas gerar --base eric --gravar`

#### Scenario: Padrão sem a sigla
- **WHEN** `[execucao] buscas` não contém `{sigla}`
- **THEN** o script termina com erro de configuração que nomeia a chave

#### Scenario: Sigla repetida
- **WHEN** duas linhas da tabela têm a sigla `eric`
- **THEN** a leitura reprova, nomeando a sigla

### Requirement: Facetas lidas da tabela
As facetas SHALL ser lidas da tabela "Facetas da questão de revisão" de `[protocolo] questoes`,
uma entrada por faceta com identificador, nome e âncora obrigatória. O identificador SHALL ter
a forma `FCTn`, em sequência a partir de FCT1, e o nome MUST NOT ser vazio. A âncora
obrigatória SHALL ser booleana, sem grafia nem caixa a conferir. As âncoras são as facetas marcadas verdadeiras, na ordem do
arquivo. Hífen dentro do nome pertence ao nome.

#### Scenario: Protocolo atual
- **WHEN** o arquivo marca FCT1 e FCT2 como âncora e FCT3 e FCT4 como não âncora
- **THEN** as âncoras lidas são FCT1 e FCT2, e `projeto mostrar --configuracao` as exibe com origem no protocolo

#### Scenario: Nome com hífen
- **WHEN** o nome de FCT3 é "Práticas do processo de ensino-aprendizagem"
- **THEN** o nome lido é o texto inteiro do campo

### Requirement: Executada e expressão de controle identificadas pela composição
O leitor SHALL identificar a executada e a expressão de controle a partir da composição lida e das
âncoras, sem texto da tabela e sem padrão do `config.toml`:

- a executada é a única expressão com um grupo de mais de uma STR;
- a expressão de controle é a única expressão cujos grupos são exatamente as STR das facetas-âncora.

Nenhum candidato, ou mais de um, MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a tabela
de expressões e os candidatos. `projeto mostrar --configuracao` SHALL exibir a executada e a expressão de controle com origem
"protocolo (composição)".

#### Scenario: Protocolo atual
- **WHEN** a composição é EB1 a EB5, com EB4 = `STR1 AND STR2 AND (STR3 OR STR4)` e
  EB5 = `STR1 AND STR2`, e as âncoras são FCT1 e FCT2
- **THEN** a executada é EB4 e a expressão de controle é EB5

#### Scenario: Duas expressões com OR
- **WHEN** EB1 passa a `STR1 AND (STR2 OR STR3)`
- **THEN** a leitura reprova, nomeando EB1 e EB4 como candidatas a executada

#### Scenario: Duas expressões de controle
- **WHEN** uma cópia acrescenta EB6 = `STR1 AND STR2`
- **THEN** a leitura reprova, nomeando EB5 e EB6 como candidatas a expressão de controle

### Requirement: Referência exibida a partir dos campos
`projeto mostrar --configuracao` SHALL exibir cada semente como referência legível, montada dos campos na ordem
autores, ano, título, veículo, volume, número, páginas e DOI, omitindo o campo vazio. A
referência exibida MUST NOT ser gravada em arquivo nem no protocolo.

#### Scenario: Campo opcional vazio
- **WHEN** uma semente não tem `paginas`
- **THEN** a referência exibida não traz marcador de páginas

### Requirement: Linha do termo confere com a validação terminológica
`--conferir` SHALL calcular a linha esperada de cada termo pela regra de
`validacao-terminologica` ("Linha do termo resulta da decisão do ReT"). A reprovação MUST
incidir só sobre "Descritores correspondentes": termo nessa linha sem decisão de descritor
reprova, e descritor decidido fora dela também, nomeando faceta, idioma, termo, linha atual e
esperada. Para "Termo livre" e "Termos sinônimos ou relacionados", a divergência entre a linha
e a decisão SHALL ser relatada, sem reprovar, salvo o termo só com sugestões, que MUST NOT ser
relatado. Planilha ausente MUST NOT reprovar o termo em "Termo livre".

#### Scenario: Descritor sem decisão
- **WHEN** a planilha de validação não existe e `ontology` está na linha "Descritores
  correspondentes" do QT1
- **THEN** `--conferir` reprova, dizendo que não há decisão de descritor para o termo

#### Scenario: Planilha ausente com todos os termos livres
- **WHEN** a planilha de validação não existe e todo termo está em "Termo livre"
- **THEN** `--conferir` não reprova pela classificação, e `projeto mostrar --pendencias` relata a
  validação pendente

#### Scenario: Descritor decidido e ainda em termo livre
- **WHEN** a planilha registra `decisao_ReT = descritor` para `ontology` (FCT1, en) na
  UNESCO, e o termo está em "Termo livre"
- **THEN** `--conferir` reprova, dizendo que a linha esperada é "Descritores correspondentes"

#### Scenario: Sinônimo de prática de busca sem decisão
- **WHEN** `atividade de ensino` está em "Termos sinônimos ou relacionados" do QT3 em pt, com
  recomendação de instrumento e sem aceite
- **THEN** `--conferir` não reprova pela classificação, e o relato diz que a posição é
  editorial

#### Scenario: Sugestão em termos relacionados
- **WHEN** `contexto educacional` está em "Termos sinônimos ou relacionados" do QT4 em pt e só
  tem sugestões, com ou sem aceite
- **THEN** `--conferir` não reprova nem relata o termo pela classificação

#### Scenario: Equivalente decidido e ainda em termo livre
- **WHEN** a planilha registra `decisao_ReT = sinônimo ou relacionado` para `thesauri` e o
  termo está em "Termo livre" do QT1 em en
- **THEN** `--conferir` não reprova pela classificação, e o relato nomeia a decisão e a linha

#### Scenario: Planilha ilegível
- **WHEN** a planilha de validação existe e não pode ser lida
- **THEN** `--conferir` termina com DADOS, e a planilha não é tratada como ausente

### Requirement: Conferência estrutural entre idiomas do quadro
`protocolo validar --termos` SHALL relatar, sem reprovar, por faceta e idioma, a contagem de termos
em cada linha, de células vazias e de células com o marcador "sem equivalente". A mesma forma
em idiomas diferentes do mesmo QT SHALL ser tratada como duplicata pelo requisito "Termo em
uma única linha do QT", e não por este relato. A conferência é lexical: MUST NOT parear
formas diferentes que designem o mesmo conceito, e a saída MUST declarar esse limite.

#### Scenario: Mesma forma em linhas diferentes
- **WHEN** `ambiente educacional` está em "Termo livre" no pt e em "Descritores
  correspondentes" no es do QT4
- **THEN** `--conferir` reprova pelo requisito de duplicata, e o relato estrutural não a
  conta como forma entre idiomas

#### Scenario: Formas diferentes do mesmo conceito
- **WHEN** `fatores de rendimento escolar` (pt) e `educational environment` (en) designam
  conceitos diferentes
- **THEN** o relatório não os pareia, e a saída diz que a conferência é lexical

#### Scenario: Contagem por faceta e idioma
- **WHEN** a FCT3 pt tem 15 termos em "Termo livre", 1 em "Descritores correspondentes" e a
  célula de "Termos sinônimos ou relacionados" vazia
- **THEN** o relatório traz as duas contagens e a célula vazia

#### Scenario: Acento distingue a forma entre idiomas
- **WHEN** `taxonomia` está em "Descritores correspondentes" no pt e `taxonomía` em "Termo
  livre" no es do QT1
- **THEN** o relatório não os pareia

#### Scenario: Célula com o marcador
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do QT4 traz só o marcador
  "sem equivalente"
- **THEN** o relatório a conta como célula sem equivalente, e não como vazia nem como termo

### Requirement: Autoteste prova as reprovações do controle terminológico
`projeto validar --autoteste` SHALL injetar, numa cópia em memória, cada defeito de forma e de
coerência do controle terminológico: título fora da forma, número divergente, duas facetas,
forma antiga, primeira célula do cabeçalho fora da forma, rótulo desconhecido, termo em duas
linhas, termo repetido entre idiomas, termo fora da linha esperada com e sem planilha, termo
de "Termos sinônimos ou relacionados" ausente da STR. Defeito não reprovado, ou reprovado com
outro código, MUST fazer o autoteste falhar.

#### Scenario: Conferência cruzada que não reprova
- **WHEN** o autoteste move, numa cópia, um termo sem decisão para "Descritores
  correspondentes" e `--conferir` não reprova
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito

#### Scenario: Duplicata entre idiomas não reprovada
- **WHEN** o autoteste põe a mesma forma em dois idiomas do mesmo QT numa cópia e `--conferir`
  não reprova
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito

#### Scenario: Forma antiga ignorada
- **WHEN** o autoteste troca, numa cópia, um título QT pelo cabeçalho antigo e a leitura não
  sai com PROTOCOLO_ILEGIVEL
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito e o código obtido

#### Scenario: Sinônimo ausente da STR
- **WHEN** o autoteste retira da cópia da STR1 um termo que está na linha "Termos sinônimos
  ou relacionados" do QT1 e `protocolo validar --expressoes` não reprova
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito

### Requirement: Conjunto-semente lido do arquivo mínimo de sementes
O conjunto-semente SHALL ser lido do arquivo TOML de `[protocolo] sementes`, uma tabela
`[[sementes]]` por estudo, com o esquema mínimo da gramática: `id`, `doi`,
`referencia_curta` e `bases`, obrigatórios, e `alinhamento_facetas`, `verificacao` e `nota`,
opcionais. Os dados bibliográficos, o resumo e as palavras-chave SHALL vir da leitura das
sementes do Zotero — viva por padrão, ou do instantâneo com `--copia` —, e o arquivo de
sementes MUST NOT guardá-los.

#### Scenario: Arquivo atual
- **WHEN** o arquivo de sementes tem as sementes de SE1 a SE19 com os campos do esquema
  mínimo, e a leitura das sementes tem um item para cada DOI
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

### Requirement: Pendência de semente relatada, sem reprovar
`projeto mostrar --pendencias` SHALL relatar, nomeando a semente, sem reprovar a leitura:

- `alinhamento_facetas` vazio ou ausente;
- alinhamento sem nenhuma faceta marcada `Sim` em "Âncora obrigatória", enquanto o
  pesquisador não decide a regra; com o alinhamento vazio, só "alinhamento a informar";
- item do Zotero sem resumo ou sem palavras-chave no item lido das sementes;
- semente sem registro na OpenAlex, quando o cache das respostas tem resultado da OpenAlex.

#### Scenario: Alinhamento a informar
- **WHEN** a semente SE3 não traz `alinhamento_facetas`
- **THEN** a leitura aprova, e `projeto mostrar --pendencias` relata SE3 com alinhamento a informar

#### Scenario: Validação sem âncora
- **WHEN** a semente SE5 traz `alinhamento_facetas = { FCT3 = "metodologia da problematização" }`,
  e FCT1 e FCT2 são as âncoras
- **THEN** a leitura aprova, e `projeto mostrar --pendencias` relata SE5 sem faceta âncora

#### Scenario: Validação sem alinhamento
- **WHEN** a semente SE3 não traz `alinhamento_facetas`
- **THEN** `projeto mostrar --pendencias` relata SE3 com alinhamento a informar, e não relata SE3 sem
  faceta âncora

#### Scenario: Resumo ausente
- **WHEN** o item do Zotero da semente SE5 não tem resumo no item lido das sementes
- **THEN** a leitura aprova, e `projeto mostrar --pendencias` relata SE5 com resumo ausente

#### Scenario: Sem cache das respostas
- **WHEN** o cache das respostas da OpenAlex não existe
- **THEN** a leitura aprova, e `projeto mostrar --pendencias` não relata semente sem registro na OpenAlex

### Requirement: Semente casada com o item do Zotero pelo DOI
A leitura SHALL casar cada semente com o item lido das sementes que tem o mesmo DOI,
comparado em caixa baixa e sem prefixo de URL. DOI do arquivo de sementes sem item, ou com
mais de um item, MUST reprovar com DADOS, nomeando a semente e o DOI. Item lido cujo DOI não
está no arquivo de sementes SHALL ser relatado, sem reprovar.

#### Scenario: DOI sem item
- **WHEN** a semente SE19 tem um DOI que nenhum item lido traz
- **THEN** a leitura reprova com DADOS, nomeando SE19, o DOI e `sementes sincronizar --gravar`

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

### Requirement: Orientação ao fim de cada bloco da conferência
A saída de `protocolo validar` SHALL terminar cada bloco (RELATOS e PROBLEMAS) com uma
orientação de procedimento. Para cada tipo de achado presente no bloco, a orientação SHALL
dizer o arquivo a ajustar e o comando a executar em seguida, uma vez por tipo e não por
ocorrência, na ordem em que os tipos aparecem no bloco. O achado que não tem ação, por ser só
medida, MUST NOT ganhar orientação. Bloco sem achado não traz orientação. A orientação MUST
NOT alterar o código de saída.

Ao menos estes tipos SHALL ter orientação:
- divergência de classificação: a linha no quadro do protocolo ou a decisão no registro, e
  `termos validar --gravar`;
- exceção de flexão órfã: retirar a entrada de `[protocolo] termos` ou devolver o termo a uma
  STR ou lista de base;
- termo da STR fora da lista escrita à mão de uma base: o `estrategia.toml` da pasta da base (`[execucao] buscas`)
  (incluir na lista ou declarar em `[[reducao]]`), e `buscas gerar --base <sigla> --gravar`;
- procedimento diferente da geração: a fonte da base e `buscas gerar --base <sigla> --gravar`.

#### Scenario: Orientação de órfãs
- **WHEN** o bloco RELATOS traz três exceções de flexão órfãs
- **THEN** o bloco termina com uma só orientação para elas, que nomeia `[protocolo] termos`

#### Scenario: Orientação de termo fora da lista
- **WHEN** o bloco PROBLEMAS traz `eric: FCT2: 'language instruction' …`
- **THEN** o bloco termina com a orientação que nomeia o `estrategia.toml` da pasta `eric` de `[execucao] buscas`, as duas
  saídas e `buscas gerar --base eric --gravar`

#### Scenario: Medida sem orientação
- **WHEN** o bloco RELATOS traz só a cobertura por faceta e a contagem por idioma
- **THEN** o bloco não traz orientação
