## ADDED Requirements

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
- **WHEN** o autoteste retira da cópia da STR1 um termo que está na linha "Termos sinônimos
  ou relacionados" do QT1 e `protocolo validar --expressoes` não reprova
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito

### Requirement: Sem mínimo de termos na STR
`protocolo validar` MUST NOT reprovar uma STR pelo número de termos: o tamanho da STR resulta do
controle terminológico.

#### Scenario: STR curta
- **WHEN** a STR1 tem poucos termos e é igual à STR gerada
- **THEN** `protocolo validar` não reprova a STR1

#### Scenario: Chave fora do esquema de [conferencia]
- **WHEN** `config.toml` traz, em `[conferencia]`, chave que o esquema não declara
- **THEN** a configuração reprova com CONFIGURACAO, nomeando a chave como desconhecida

## MODIFIED Requirements

### Requirement: Arquivo mínimo de sementes fora do esquema reprova
Arquivo de sementes ausente MUST terminar com CONFIGURACAO, nomeando a chave e o caminho.
MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a semente e o campo: TOML inválido; campo
obrigatório ausente ou de tipo errado; campo desconhecido; `id` fora da forma `SEn`,
repetido ou fora da sequência a partir de SE1; `doi` ausente, fora da forma `10.x/…` ou
repetido; base fora da tabela de bases, com outra grafia ou repetida; chave de
`alinhamento_facetas` fora da tabela de facetas, ou com frase vazia.

#### Scenario: Lacuna na numeração
- **WHEN** o arquivo tem SE1, SE2 e SE4, sem SE3
- **THEN** a leitura reprova, nomeando SE4 e o `id` esperado, SE3

#### Scenario: Sigla com outra grafia
- **WHEN** a semente SE2 cita a base `WoS` e a tabela de bases declara `wos`
- **THEN** a leitura reprova, nomeando SE2 e a sigla

#### Scenario: Faceta inexistente no alinhamento
- **WHEN** a semente SE7 traz `alinhamento_facetas = { FCT9 = "ontologia" }` e a tabela de
  facetas vai até FCT4
- **THEN** a leitura reprova, nomeando SE7 e a faceta

#### Scenario: Frase de alinhamento vazia
- **WHEN** a semente SE7 traz `alinhamento_facetas = { FCT1 = "" }`
- **THEN** a leitura reprova, nomeando SE7 e FCT1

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
quadro em mais de uma faceta; expressão sem as âncoras; executada que não seja a união das
específicas; semente sem base ou com base fora da tabela de bases; dimensão de critério em
uso não declarada no protocolo. A expressão de controle ser a conjunção das âncoras é garantida pela
identificação ("Executada e expressão de controle identificadas pela composição") e não é conferida de novo.
Os parâmetros de qualidade são validados na leitura da tabela "Parâmetros de qualidade da
busca" e, no padrão, na leitura de `config.toml`, não na coerência do protocolo.

#### Scenario: Termo da string fora do quadro
- **WHEN** uma STR contém um termo que não consta das linhas do QT que compõem a STR da sua
  faceta
- **THEN** `protocolo validar` reprova, nomeando a faceta e o termo

#### Scenario: STR divergente da gerada
- **WHEN** o QT3 deixou de ter `practice` e a STR3 do protocolo ainda o contém, ou o QT3
  ganhou um termo que a STR não tem
- **THEN** `protocolo validar` reprova, nomeando a faceta, os termos a mais e a menos,
  `termos validar --gravar` como correção normal e `expressoes gerar` para o detalhe

#### Scenario: Subsumido presente na STR
- **WHEN** a STR1 contém `"ontology"` e `"domain ontology"`
- **THEN** `protocolo validar` reprova a STR1 como divergente da gerada, nomeando `domain ontology`
  como subsumido por `ontology`

#### Scenario: Termo em duas facetas do quadro
- **WHEN** `nível de ensino` consta do QT2 e do QT4
- **THEN** `protocolo validar` reprova, nomeando o termo e as duas facetas

#### Scenario: Mesma forma em idiomas da mesma faceta
- **WHEN** `contexto de uso` consta das colunas pt e es do QT4
- **THEN** `protocolo validar` não reprova por atribuição única

#### Scenario: Dimensão de critério com grafia do protocolo
- **WHEN** a lista de dimensões em uso tem "Idioma" e o protocolo declara CE3 com "Idioma"
- **THEN** `protocolo validar` não reprova por dimensão de critério

#### Scenario: Distribuição das sementes não é declarada em prosa
- **WHEN** o conjunto-semente está só no arquivo de sementes, sem parágrafo de incidências
  no protocolo
- **THEN** `protocolo validar` não reprova por distribuição; a distribuição por base é calculada do
  campo `bases` do arquivo e exibida

### Requirement: Resumo do autoteste distingue caso não executado
O resumo do autoteste SHALL informar à parte os casos não executados e o motivo, e MUST NOT
contá-los como casos com o resultado esperado.

#### Scenario: Arquivos alimentados ausentes
- **WHEN** `projeto validar --autoteste` roda sem os arquivos alimentados das pastas versionadas
- **THEN** o resumo diz que os casos desses arquivos não foram executados e por quê, em vez
  de contá-los como zero casos aprovados

### Requirement: Critério de elegibilidade tem justificativa

Todo critério da tabela de critérios de elegibilidade SHALL ter a coluna "Justificativa"
preenchida. Célula vazia, ou só com espaço ou traço, MUST reprovar `protocolo validar --criterios`, nomeando o
ID do critério.

#### Scenario: Critério sem justificativa

- **WHEN** a linha do CE6 tem a coluna "Justificativa" vazia
- **THEN** `protocolo validar --criterios` reprova, nomeando CE6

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

### Requirement: Célula vazia admitida no controle terminológico
Uma célula de idioma de qualquer linha do QT MAY estar vazia. A conferência MUST NOT
reprovar a célula vazia: sem decisão de validação, as linhas de descritores e de sinônimos ou
relacionados ficam vazias, e essa é a classificação correta. A célula vazia de outro idioma,
numa linha em que a língua nativa tem termo, é pendência de `termos validar`
("Completude de idiomas na etapa 1", em `validacao-terminologica`), e não reprovação.

#### Scenario: Linha de descritores vazia
- **WHEN** nenhuma célula da linha "Descritores correspondentes" do QT2 tem termo
- **THEN** `protocolo validar` não reprova por célula vazia

#### Scenario: Célula vazia com termo na língua nativa
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do QT1 está vazia e a de `pt`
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
- **WHEN** `ontology` consta das linhas "Termo livre" e "Descritores correspondentes" do QT1,
  em `en`
- **THEN** `protocolo validar` reprova, nomeando FCT1, `en`, `ontology` e as duas linhas

#### Scenario: Termo repetido na mesma célula
- **WHEN** a lista `livre` de FCT1 em `pt` traz `ontologia` e `Ontologia`
- **THEN** `protocolo validar` reprova, nomeando FCT1, `pt`, `ontologia` e a linha "Termo livre"

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `educacional` consta da linha "Termo livre" do QT2 em `pt` e em `es`
- **THEN** `protocolo validar` reprova, nomeando QT2, `educacional` e as duas células

#### Scenario: Mesma forma em linhas diferentes entre idiomas
- **WHEN** `ambiente educacional` está em "Termo livre" no `pt` e em "Descritores
  correspondentes" no `es` do QT4
- **THEN** `protocolo validar` reprova, nomeando QT4, a forma e as duas células

#### Scenario: Acento distingue a forma
- **WHEN** `taxonomia` está no `pt` e `taxonomía` no `es` do mesmo QT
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
  correspondentes" do QT1
- **THEN** `protocolo validar` reprova, dizendo que não há decisão de descritor para o termo

#### Scenario: Planilha ausente com todos os termos livres
- **WHEN** a planilha de validação não existe e todo termo está em "Termo livre"
- **THEN** `protocolo validar` não reprova pela classificação, e `projeto mostrar --pendencias` relata a
  validação pendente

#### Scenario: Descritor decidido e ainda em termo livre
- **WHEN** a planilha registra `decisao_ReT = descritor` para `ontology` (FCT1, en) na
  UNESCO, e o termo está em "Termo livre"
- **THEN** `protocolo validar` reprova, dizendo que a linha esperada é "Descritores correspondentes"

#### Scenario: Sinônimo de prática de busca sem decisão
- **WHEN** `atividade de ensino` está em "Termos sinônimos ou relacionados" do QT3 em pt, com
  recomendação de instrumento e sem aceite
- **THEN** `protocolo validar` não reprova pela classificação, e o relato diz que a posição é
  editorial

#### Scenario: Sugestão em termos relacionados
- **WHEN** `contexto educacional` está em "Termos sinônimos ou relacionados" do QT4 em pt e só
  tem sugestões, com ou sem aceite
- **THEN** `protocolo validar` não reprova nem relata o termo pela classificação

#### Scenario: Equivalente decidido e ainda em termo livre
- **WHEN** a planilha registra `decisao_ReT = sinônimo ou relacionado` para `thesauri` e o
  termo está em "Termo livre" do QT1 em en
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
  correspondentes" no es do QT4
- **THEN** `protocolo validar` reprova pelo requisito de duplicata, e o relato estrutural não a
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

## REMOVED Requirements

### Requirement: Resultado parcial do autoteste declarado
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Autoteste parcial declarado como parcial», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Parâmetros estruturais só do protocolo
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Parâmetros estruturais lidos só do protocolo», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Autoteste prova as reprovações do controle terminológico
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Autoteste prova a reprovação do controle terminológico», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Sem mínimo de termos por STR
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Sem mínimo de termos na STR», com o texto vigente e as recusas como casos da recusa genérica.
