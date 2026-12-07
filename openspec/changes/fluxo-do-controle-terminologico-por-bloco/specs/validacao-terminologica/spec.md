## ADDED Requirements

### Requirement: Trava da etapa 2 por subbloco
A ocorrência do Bloco 1.1 (consistência estrutural do quadro), do Bloco 2 (dessincronia do
registro) ou do nível geral MUST impedir toda a etapa 2 do `termos buscar --gravar`: nenhuma
requisição SHALL ser feita, o registro e o protocolo SHALL ficar idênticos, a saída SHALL
nomear cada ocorrência com o comando que a corrige, e o código SHALL ser REPROVADO. A
ocorrência dos Blocos 1.2 a 1.4 MUST NOT impedir a etapa 2: o `--gravar` SHALL consultar e
gravar os demais termos e SHALL pular só os termos da ocorrência — o termo dela e, na célula
pendente, os termos nativos da linha —, que ficam aguardando consulta, e a saída SHALL nomear
cada termo pulado. A ocorrência no nível do CT (forma entre idiomas) não pula termo. A
divergência só relatada e as ocorrências do Bloco 3 MUST NOT travar.

#### Scenario: Consistência reprovada
- **WHEN** um termo consta de duas linhas do mesmo CT e idioma e se executa `termos buscar
  --gravar`
- **THEN** nenhuma requisição é feita, nada é gravado, a saída nomeia o Bloco 1.1, e o código
  é REPROVADO

#### Scenario: Padronização pendente pula o termo
- **WHEN** a única ocorrência dos Blocos 1 e 2 é a proposta de caixa baixa de `Taxonomia`, sem
  recusa, com `Taxonomia` aguardando consulta, e se executa `termos buscar --gravar`
- **THEN** os demais termos aguardando consulta são consultados e gravados, `Taxonomia` não é
  consultado e é nomeado como pulado, e o código é OK

#### Scenario: Padronização recusada não pula
- **WHEN** a única proposta de padronização é a de um termo cuja tabela traz a recusa do ReT
- **THEN** o `termos buscar --gravar` consulta o termo

#### Scenario: Célula pendente pula a linha
- **WHEN** a célula `en` de "Termo livre" do CT1 está vazia, com `vocabulário controlado` em
  `pt` na mesma linha aguardando consulta, e se executa `termos buscar --gravar`
- **THEN** os demais termos são consultados, e `vocabulário controlado` fica aguardando
  consulta, nomeado como pulado

#### Scenario: Versão recém-incluída
- **WHEN** o ReT inclui uma versão nova na célula `en` de um CT, o registro ainda não tem a
  tabela dela e se executa `termos buscar --gravar`
- **THEN** a dessincronia (Bloco 2) trava toda a busca, nada é gravado, e a saída indica
  `termos validar --gravar` antes da busca

#### Scenario: Divergência só relatada
- **WHEN** a única ocorrência é a divergência de "Descritores correspondentes" só relatada,
  com termo ainda sem aceite
- **THEN** o `termos buscar --gravar` executa a etapa 2

### Requirement: Aplicação da padronização ao quadro
`termos padronizar` SHALL resolver só o Bloco 1 no que tem resposta única, sem rede: retirar o
termo repetido na célula e a duplicata pela precedência publicada, e trocar o termo pela forma
base e pela caixa baixa propostas (preservando sigla e palavra com maiúscula interna). A troca
MUST NOT ser aplicada ao termo com recusa nem quando a forma resultante já consta do mesmo CT
e idioma; nesse caso, a listagem SHALL dizer que fica a decidir à mão. Hífen, forma igual entre
idiomas, célula pendente de idioma e atribuição única MUST NOT ser aplicados. Sem `--gravar`,
SHALL imprimir as trocas e retiradas que faria e MUST NOT alterar arquivo. Com `--gravar`,
SHALL editar o quadro, regenerar as STRs divergentes e sincronizar o registro com o quadro: a
troca só de caixa mantém a tabela do termo, e a troca de número põe a forma base aguardando
consulta. MUST NOT adotar termo, gravar aceite nem consultar instrumento. Termina com a
listagem de `termos validar`.

#### Scenario: Forma base aplicada
- **WHEN** o CT1 pt traz `ontologias`, sem `ontologia`, e se executa `termos padronizar
  --gravar`
- **THEN** o quadro passa a trazer `ontologia`, a STR do CT1 é regenerada, a tabela de
  `ontologia` entra aguardando consulta e a de `ontologias` sai, e nenhuma requisição é feita

#### Scenario: Caixa aplicada
- **WHEN** o CT1 pt traz `Taxonomia` e `UNESCO`, e se executa `termos padronizar --gravar`
- **THEN** o quadro passa a trazer `taxonomia`, mantém `UNESCO`, e a tabela de `taxonomia`
  conserva consulta e aceite

#### Scenario: Forma já no CT
- **WHEN** o CT3 en traz `teaching methods` em "Descritores correspondentes" e `teaching
  method` em "Termos sinônimos ou relacionados"
- **THEN** a troca não é aplicada, e a listagem diz que fica a decidir à mão

#### Scenario: Sem gravar
- **WHEN** se executa `termos padronizar`
- **THEN** a saída lista as trocas e retiradas que seriam feitas, e nenhum arquivo é alterado

#### Scenario: Hífen não aplicado
- **WHEN** o mesmo CT e idioma trazem `ensino-aprendizagem` e `ensino aprendizagem`
- **THEN** `termos padronizar --gravar` não altera nenhum dos dois, e a ocorrência continua no
  Bloco 1

### Requirement: Recusa da padronização pelo ReT
A tabela do termo SHALL admitir `recusa_padronizacao`, texto escrito pelo pesquisador com o
motivo. Com o campo preenchido, as propostas de padronização em que o termo figura MUST NOT
ser listadas como pendência nem aplicadas, e a listagem SHALL contá-las no resumo. O campo
SHALL ser preservado pela regravação enquanto o termo estiver no quadro, inclusive na tabela
aguardando consulta, e sai com a tabela quando o termo sai do quadro. Valor que não seja texto
MUST reprovar a leitura, nomeando a tabela.

#### Scenario: Nome próprio recusado
- **WHEN** a tabela de `Bloom` traz `recusa_padronizacao = "nome próprio"`
- **THEN** a caixa baixa de `Bloom` não é listada nem aplicada, e o resumo conta uma recusa

#### Scenario: Recusa sobrevive à regravação
- **WHEN** `termos validar --gravar` regrava o registro e a tabela recusada aguarda consulta
- **THEN** a tabela continua com `recusa_padronizacao`

#### Scenario: Recusa não textual
- **WHEN** a tabela traz `recusa_padronizacao = true`
- **THEN** a leitura reprova, nomeando a tabela e o campo

### Requirement: Autoteste da padronização aplicada e da recusa
O autoteste SHALL verificar, sobre cópias, que `termos padronizar --gravar` não faz
requisição, não aplica troca a termo com recusa nem a forma já no CT, mantém a tabela na troca
só de caixa e põe a forma base aguardando consulta; que a padronização pendente e a
dessincronia bloqueiam o `termos buscar --gravar` e a recusa libera; e que o plural com
exceção declarada no arquivo de flexões é apontado. Cada regra MUST ter um caso que falha quando ela é desligada.

#### Scenario: Recusa ignorada
- **WHEN** a aplicação troca a forma de um termo com recusa
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Trava da padronização desligada
- **WHEN** o `termos buscar --gravar` consulta com proposta de padronização sem recusa
- **THEN** o autoteste falha, nomeando o caso

## MODIFIED Requirements

### Requirement: Dois comandos do controle terminológico
O passo SHALL ter dois comandos, mais a aplicação da padronização (requisito "Aplicação da
padronização ao quadro"). `termos validar` SHALL executar a etapa 1, do quadro completo
(consistência do quadro, padronização da forma e completude de idiomas), a listagem e a
sugestão de versão nas células pendentes de idioma (requisito "Sugestão dos instrumentos para
célula pendente"), e para isso SHALL consultar os instrumentos, sem revalidar termo já no
quadro nem termo congelado. Sem `--gravar`, MUST NOT alterar arquivo. Com `--gravar`, SHALL
sincronizar o registro com o quadro, adotar o termo recomendado com `aceite_ReT = true`,
incluir na célula pendente o candidato mais próximo, retirar as duplicatas, aplicar ao quadro
as ações decorrentes do registro e regenerar as STRs; MUST NOT aplicar a padronização.
`termos buscar` SHALL executar a etapa 2, dos vocabulários controlados (busca de descritor e
sinônimo, termos em outros idiomas), e, com `--gravar`, sob a trava por subbloco (requisito
"Trava da etapa 2 por subbloco");
ele grava só o registro e MUST NOT editar o protocolo nem imprimir a listagem de `termos
validar`. Sem opção, `termos buscar` SHALL imprimir o plano do `--gravar` — o que trava toda a
busca, os termos que seriam consultados, com os instrumentos, e os que seriam pulados —, sem
rede e sem gravar, MUST NOT imprimir a listagem de `termos validar`, e SHALL sair com REPROVADO
quando o `--gravar` seria travado. Nenhum dos comandos MUST exigir sigla de instrumento.

#### Scenario: Sem parâmetro
- **WHEN** se executa `termos validar` com célula pendente de idioma
- **THEN** a saída traz as pendências sobre o registro vigente, inclusive as da etapa 1,
  consulta os instrumentos só para a célula pendente e não altera arquivo algum

#### Scenario: Sem célula pendente
- **WHEN** se executa `termos validar` e não há célula pendente de idioma
- **THEN** nenhuma requisição de rede é feita e nenhum arquivo é alterado

#### Scenario: Listar explícito
- **WHEN** se executa `termos validar --listar`
- **THEN** o resultado é o mesmo da execução sem parâmetro

#### Scenario: Sincronizar sem busca
- **WHEN** o quadro ganhou `taxonomia` e perdeu `taxonomias`, e se executa `termos validar
  --gravar`
- **THEN** a tabela de `taxonomia` entra no registro aguardando consulta, a de `taxonomias`
  sai, as células pendentes são consultadas, e a listagem recomenda `termos buscar --gravar`
  para a busca dos termos do quadro

#### Scenario: Gravar
- **WHEN** se executa `termos buscar --gravar` e os Blocos 1 e 2 não têm ocorrência que trave
  toda a busca
- **THEN** os termos sem consulta são consultados e o registro é gravado; o protocolo não é
  editado, a listagem de `termos validar` não é impressa, e a saída termina com o resumo e a
  indicação de `termos validar`

#### Scenario: Plano da busca
- **WHEN** se executa `termos buscar` sem opção
- **THEN** a saída traz os termos que o `--gravar` consultaria e os que pularia, sem a
  listagem de `termos validar`, nenhuma requisição é feita e nada é gravado; com ocorrência no
  Bloco 1.1 ou no Bloco 2, a saída as nomeia e o código é REPROVADO

#### Scenario: Buscar com pendência na etapa 1
- **WHEN** se executa `termos buscar --gravar` e a célula `en` de "Termos sinônimos ou
  relacionados" do CT1 está vazia, com termo em `pt` na mesma linha
- **THEN** a busca corre para os demais termos, os termos `pt` da linha ficam aguardando
  consulta e são nomeados como pulados, o protocolo não é editado, e o código é OK

### Requirement: Listagem só das pendências
A listagem SHALL trazer uma linha de resumo e só o que está pendente, organizado por bloco
de verificação, depois por CT, depois por termo (com o idioma), com cada ocorrência
acompanhada da sugestão. Os blocos SHALL ser: 1, consistência do quadro, dividido em 1.1
(duplicados, repetição, termo em mais de uma linha, atribuição única e o mais que reprova no
quadro), 1.2 (completude de idiomas: célula pendente), 1.3 (singular e plural: forma base,
inclusive indecidível, e consulta anterior ao casamento pela forma base) e 1.4 (caixa, hífen e
forma igual entre idiomas); 2, sincronia do registro (a dessincronia); 3, validação nos
instrumentos (os termos aguardando consulta, os aceites a dar, a validação manual, os
congelados em instrumento retirado, os termos a adotar, as ações sobre o quadro e os
candidatos em outros idiomas). Os blocos e subblocos SHALL aparecer sempre, cada título dizendo
se trava toda a busca ou pula o termo, e o vazio SHALL trazer "— sem ocorrências". Cada
ocorrência do Bloco 1 SHALL nomear o que a corrige: `termos
padronizar --gravar` para repetição, duplicata, forma base e caixa; a edição do quadro pelo
ReT ou a recusa no registro para hífen e forma igual entre idiomas; a versão ou o marcador,
com `termos sugerir` e `versoes validar`, para a célula pendente; a edição do quadro pelo ReT
ou a recusa para o plural de forma base indecidível; e a edição do quadro para a atribuição
única. A ocorrência
que não se localiza num CT SHALL ficar no nível geral. De cada termo, SHALL mostrar só o
primeiro dos termos localizados, com a contagem dos demais, que ficam no registro. Sem
pendência em bloco algum, SHALL dizer também "Nada pendente".

#### Scenario: Termo sem pendência
- **WHEN** um termo tem consulta e aceite, e a linha dele confere com a recomendação
- **THEN** o termo não aparece na listagem

#### Scenario: Parecer a dar com várias sugestões
- **WHEN** `educational` está sem aceite, com várias sugestões no registro
- **THEN** a listagem mostra o termo com a primeira sugestão e a contagem das demais, e a
  lista inteira continua no registro

#### Scenario: Sigla recusada
- **WHEN** se executa `termos validar unesco`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

#### Scenario: Ocorrência por bloco, CT e termo
- **WHEN** `tesauro` está no CT1 em `pt` e em `es`, ambos ausentes do registro
- **THEN** a listagem traz, no bloco 2, o CT1 e, sob ele, os nós `'tesauro' (pt)` e
  `'tesauro' (es)`, cada um com a dessincronia e a sugestão de `termos validar --gravar` e,
  depois, `termos buscar --gravar`

#### Scenario: Célula pendente de idioma listada
- **WHEN** a célula `es` de "Termos sinônimos ou relacionados" do CT2 está vazia e a de `pt`
  traz `educacional`
- **THEN** a listagem traz, no Bloco 1.2 e sob o CT2, o nó da linha com `educacional` e `es`, e
  a célula vazia com as saídas (versão ou marcador) e as sugestões, e declara que a completude
  é conferida por célula

#### Scenario: Bloco sem ocorrência
- **WHEN** só o Bloco 3 tem ocorrência
- **THEN** a listagem traz os Blocos 1.1 a 1.4 e o Bloco 2, cada um com "— sem ocorrências",
  antes do Bloco 3

#### Scenario: Comando de correção no Bloco 1
- **WHEN** o Bloco 1.3 traz a proposta de forma base de `ontologias`
- **THEN** a ocorrência indica `termos padronizar --gravar` e a recusa no registro

### Requirement: Registro por termo em TOML
O registro SHALL ser um único TOML, no caminho de `[dados] validacao`, com uma tabela
`[[termos]]` por termo do quadro, identificada por `faceta`, `idioma` e `termo_informado`. Os
campos do script SHALL ser `consultado_em`, `termos_localizados`, `termo_recomendado` e
`recomendacao`, nessa ordem; os do pesquisador, `recusa_padronizacao`, `termo_adotado` e
`aceite_ReT`, este por último. `aceite_ReT` SHALL ser booleano ou vazio, e o vazio ou a
ausência significam sem decisão. A leitura SHALL aceitar o layout anterior e convertê-lo em
memória: `termo` → `termo_informado`, `termos_recomendados` → `termos_localizados`,
`parecer_ReT = ok`/`não` → `aceite_ReT = true`/`false`, e valor vazio → sem decisão; o
primeiro `--gravar` SHALL regravar o arquivo no layout novo, preservando os demais campos.
Nome antigo e nome novo na mesma tabela, campo desconhecido, campo retirado (`instrumento`,
`termo_encontrado`, `encontrados`), identificação ausente ou chave repetida MUST reprovar,
nomeando a tabela.

#### Scenario: Termo com descritor
- **WHEN** `teaching methods` (FCT3, en) foi consultado e a UNESCO o devolveu como preferido
- **THEN** a tabela traz, nessa ordem, `consultado_em`, `termos_localizados = ["Teaching
  methods (unesco)"]`, `termo_recomendado = "teaching method"`, `recomendacao = "descritor"`,
  `termo_adotado = ""` e `aceite_ReT = ""`

#### Scenario: Termo aguardando consulta
- **WHEN** um termo do quadro ainda não foi consultado
- **THEN** a tabela existe só com `faceta`, `idioma` e `termo_informado`, e a ausência de
  `consultado_em` significa "aguardando consulta"

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `ontologia` consta da FCT1 em `pt` e em `es`
- **THEN** há duas tabelas, uma por idioma, e nenhuma reprova por chave repetida

#### Scenario: Campo desconhecido
- **WHEN** uma tabela traz `decisao_ReT`
- **THEN** a leitura reprova, nomeando a tabela e o campo

#### Scenario: Formato anterior
- **WHEN** o arquivo traz tabelas `[[decisoes]]`
- **THEN** a leitura reprova, dizendo que o registro passou a ser por termo em `[[termos]]`

#### Scenario: Layout anterior migrado
- **WHEN** uma tabela traz `termo`, `termos_recomendados` e `parecer_ReT = "ok"`
- **THEN** a leitura os aceita como `termo_informado`, `termos_localizados` e
  `aceite_ReT = true`, e o `--gravar` seguinte regrava a tabela no layout novo

#### Scenario: Nome antigo e nome novo juntos
- **WHEN** a mesma tabela traz `termo` e `termo_informado`
- **THEN** a leitura reprova, nomeando a tabela e os dois nomes

### Requirement: Termos localizados com o instrumento
`termos_localizados` SHALL ser uma lista de termos, cada um com o instrumento que o devolveu
entre parênteses, na forma devolvida, gravada antes de `termo_recomendado`; com recomendação,
o primeiro é o termo recomendado, e os demais vão do mais ao menos semelhante ao termo
buscado, pela grafia. Sem nada devolvido, a lista é `["sem sugestões"]`, e o script SHALL
preencher `aceite_ReT = true` quando ele estiver sem decisão e a lista for `["sem
sugestões"]`. Na tabela de termo consultado, `termo_adotado` e `aceite_ReT` SHALL ser gravados
mesmo vazios.

#### Scenario: Termo sem sugestões
- **WHEN** nenhum instrumento devolve casamento nem sugestão para o termo consultado
- **THEN** a tabela traz `termos_localizados = ["sem sugestões"]` e `aceite_ReT = true`,
  preenchido pelo script, sem sobrescrever aceite já dado

#### Scenario: Ordem por semelhança
- **WHEN** a UNESCO sugere `Self instruction`, `Teaching method innovations` e `Teaching
  methods` para `teaching method`
- **THEN** a lista vai na ordem `Teaching methods (unesco)`, `Teaching method innovations
  (unesco)`, `Self instruction (unesco)`

#### Scenario: Campos do pesquisador visíveis
- **WHEN** um termo foi consultado e o ReT ainda não deu aceite
- **THEN** a tabela termina com `termo_adotado = ""` e `aceite_ReT = ""`, nessa ordem

### Requirement: Domínio da recomendação e do aceite
`recomendacao` SHALL admitir só `descritor`, `sinônimo` ou vazio, e é preenchida pelo script.
`aceite_ReT` SHALL ser `true`, `false` ou vazio (`""`), e o vazio ou a ausência significam sem
decisão; é preenchido pelo pesquisador. Outro valor de `aceite_ReT`, ou `recomendacao` fora do
domínio, MUST reprovar em `termos validar` e em `documentos validar`, nomeando o termo e o
valor. O script MUST NOT recomendar termo livre.

#### Scenario: Parecer fora do domínio
- **WHEN** a tabela de `ontology` traz `aceite_ReT = "aceito"`
- **THEN** `documentos validar` reprova, nomeando o termo e os valores `true`, `false` e vazio

#### Scenario: Recomendação termo livre
- **WHEN** a tabela traz `recomendacao = "termo livre"`
- **THEN** a leitura reprova, nomeando os valores `descritor` e `sinônimo`

#### Scenario: Caixa diferente
- **WHEN** a tabela traz `aceite_ReT = "OK"`
- **THEN** a leitura reprova, porque o aceite é booleano ou vazio e não admite outro texto

### Requirement: Padronização da forma proposta
A fase de padronização SHALL relatar, por CT, termo e idioma, os termos cuja forma destoa das
demais em hífen, com a forma proposta; todo termo com palavra de inicial maiúscula (fora de
sigla e de palavra com maiúscula interna), com a forma em caixa baixa recomendada; e todo
termo flexionado, com a forma base recomendada, qualquer que seja o número ou a caixa dos
demais termos. A forma base SHALL vir só das regras de flexão do projeto: o controle
terminológico MUST NOT usar as exceções do arquivo de flexões, que servem só à geração das
expressões de busca por base, de modo que o termo no plural é relatado mesmo com exceção
declarada, e cabe ao ReT ignorar a proposta ou recusá-la no registro. Quando as regras dão mais
de um candidato a forma base, o termo SHALL ser relatado com os candidatos, para decisão do
ReT, e `termos padronizar` MUST NOT trocá-lo; quando a regra não se aplica ao termo (por
exemplo, termo com conjunção), ele não é relatado por número. A proposta sem recusa SHALL ser
ocorrência do Bloco 1.3 (número) ou 1.4 (caixa, hífen, forma entre idiomas) e pular o termo no
`termos buscar --gravar` (requisito "Trava da etapa 2 por subbloco"), e MUST NOT reprovar a
consistência nem alterar o quadro fora de `termos padronizar --gravar`. O termo com hífen
SHALL ser um termo único: a forma com hífen e a forma com espaço, e o termo com hífen e as
palavras que o compõem, MUST NOT ser tratados como repetição nem como duplicata.

#### Scenario: Plural entre singulares
- **WHEN** o CT1 pt traz `ontologias` ao lado de termos no singular
- **THEN** a listagem recomenda a forma base `ontologia`, nada é gravado, e a consistência não
  reprova

#### Scenario: Plural sem maioria no singular
- **WHEN** a célula traz só `ontologias` e `taxonomias`
- **THEN** a listagem recomenda `ontologia` e `taxonomia`

#### Scenario: Termo na forma base
- **WHEN** a célula traz só `ontologia` e `taxonomia`
- **THEN** a fase não relata termo por número

#### Scenario: Singular terminado em s
- **WHEN** o CT1 en traz `thesaurus`
- **THEN** a fase não recomenda a falsa forma base `thesauru`

#### Scenario: Caixa sem maioria em minúsculas
- **WHEN** a célula traz só `Taxonomia`, `Ontologia` e `UNESCO`
- **THEN** a listagem recomenda `taxonomia` e `ontologia`, e não relata a sigla

#### Scenario: Hífen divergente
- **WHEN** o mesmo CT e idioma trazem `ensino-aprendizagem` e `ensino aprendizagem`
- **THEN** a listagem aponta as duas formas e propõe uma delas

#### Scenario: Plural com exceção declarada
- **WHEN** o CT3 en traz `teaching methods`, e o arquivo de flexões declara exceção para ele
- **THEN** a listagem recomenda a forma base `teaching method` no Bloco 1

#### Scenario: Número indecidível
- **WHEN** o CT4 pt traz `fatores de rendimento escolar`, e as regras dão os candidatos `fator
  de rendimento escolar` e `fatore de rendimento escolar`
- **THEN** a listagem aponta o termo no Bloco 1 com os dois candidatos, e `termos padronizar
  --gravar` não o troca

#### Scenario: Regra não aplicável
- **WHEN** o termo tem conjunção, e a regra de flexão não se aplica a ele
- **THEN** a fase não relata o termo por número

#### Scenario: Termo com hífen é termo único
- **WHEN** a célula traz `ensino-aprendizagem`, `ensino` e `aprendizagem`
- **THEN** são três termos distintos: nenhuma repetição é relatada, nenhuma proposta é feita e
  `termos padronizar --gravar` não retira nenhum deles

#### Scenario: Hífen e espaço não são repetição
- **WHEN** o mesmo CT e idioma trazem `ensino-aprendizagem` e `ensino aprendizagem`
- **THEN** a consistência não reprova por repetição nem por duplicata, e a diferença de hífen é
  relatada como proposta no Bloco 1

### Requirement: Adoção do termo recomendado com o aceite
Com `aceite_ReT = true` e `termo_adotado` vazio, `termos validar --gravar` SHALL adotar
`termo_recomendado` quando a forma dele difere da de `termo_informado` pela normalização, haja
ou não `recomendacao`. A listagem sem `--gravar` SHALL anunciar o que será adotado. Com
`aceite_ReT = false` ou sem decisão, nada SHALL ser adotado. O script MUST NOT sobrescrever
`termo_adotado` preenchido.

#### Scenario: Adoção do termo recomendado
- **WHEN** o ReT preenche `aceite_ReT = true` em `técnica de enseñanza`, com `recomendacao =
  "sinônimo"` e lista começada por `Método de enseñanza (unesco)`, e deixa `termo_adotado`
  vazio
- **THEN** o `--gravar` seguinte grava `termo_adotado = "método de enseñanza"`, e a listagem
  mostra a ação de substituir o termo no quadro; termo adotado já preenchido não é
  sobrescrito

#### Scenario: Sugestão mais próxima adotada
- **WHEN** `taxonomia` tem `aceite_ReT = true`, nenhuma recomendação e a sugestão mais próxima
  `Taxonomias (unesco)`
- **THEN** `termo_recomendado` é `taxonomia`, e nada é adotado, porque a forma base da
  sugestão é a do termo

#### Scenario: Aceite falso não adota
- **WHEN** `taxonomia` tem `aceite_ReT = false` e `termo_recomendado` diferente do termo
- **THEN** nada é adotado, e o quadro mantém `taxonomia`

#### Scenario: Forma igual à do termo
- **WHEN** `ontology` tem `aceite_ReT = true`, `recomendacao = "descritor"` e a lista
  `["Ontology (unesco)"]`
- **THEN** nada é adotado, porque `termo_recomendado` é `ontology`

### Requirement: Termo recomendado calculado
`termo_recomendado` SHALL ser calculado a partir do rótulo, sem o instrumento, mais próximo de
`termo_informado` entre os itens de `termos_localizados`, e gravado na forma base, quando as
regras de flexão a decidem (sem as exceções do arquivo de flexões), e em caixa baixa, preservando sigla e palavra com
maiúscula interna; onde o número é indecidível, fica o número do rótulo. Com `recomendacao`
preenchida, o rótulo SHALL ser o do primeiro item, que é o termo recomendado, ainda que a
lista traga item de consulta anterior; as sugestões por prefixo não entram no grupo. Sem
recomendação, SHALL considerar todos os itens. Sem sugestões, SHALL ser o próprio
`termo_informado`. O `--gravar` SHALL recalcular e regravar o campo; `termos_localizados`
conserva a forma do instrumento.

#### Scenario: Vários itens sem recomendação
- **WHEN** `termos_localizados` traz `Teaching methods (unesco)`, `Teaching method innovations
  (unesco)` e `Self instruction (unesco)`, sem recomendação
- **THEN** `termo_recomendado` vem do item mais próximo de `termo_informado` pela grafia, na
  forma base e em caixa baixa: `teaching method`

#### Scenario: Grupo da recomendação
- **WHEN** `recomendacao = "descritor"` e uma tabela anterior traz `Ontology (unesco)` seguido
  de `Ontologies (eric)`
- **THEN** `termo_recomendado` é `ontology`, e `Ontologies` não é escolhido

#### Scenario: Sem sugestões
- **WHEN** `termos_localizados = ["sem sugestões"]`
- **THEN** `termo_recomendado` é o próprio `termo_informado`

### Requirement: Autoteste da trava e da versão
O autoteste SHALL verificar, sobre quadros e respostas em memória:

- que a célula vazia de outro idioma é pendência e pula os termos nativos da linha na etapa 2;
- que o marcador libera a célula;
- que a reprovação da consistência do quadro e a dessincronia do registro travam toda a etapa
  2, que a padronização sem recusa pula só o termo, e que a divergência só relatada não trava;
- que `versoes validar` não grava, não sugere "Termo livre" e não sugere linha por prefixo.

Cada regra MUST ter um caso que falha quando ela é desligada.

#### Scenario: Trava desligada
- **WHEN** o `--gravar` consulta o termo nativo da linha de uma célula pendente de idioma
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Versão gravada
- **WHEN** `versoes validar` altera o registro ou o protocolo
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Linha por prefixo
- **WHEN** `versoes validar` sugere linha para candidato só com sugestões por prefixo
- **THEN** o autoteste falha, nomeando o caso

## REMOVED Requirements

### Requirement: Reprovação da consistência do quadro bloqueia a etapa 2
**Reason**: a trava passou a ser por subbloco: a consistência estrutural e a dessincronia
travam toda a busca, e a célula pendente e a padronização pulam só os termos delas (decisões
do pesquisador de 2026-12-07).
**Migration**: requisito "Trava da etapa 2 por subbloco"; antes de `termos buscar --gravar`,
rodar `termos padronizar --gravar` e `termos validar --gravar` para que nenhum termo fique
pulado.
