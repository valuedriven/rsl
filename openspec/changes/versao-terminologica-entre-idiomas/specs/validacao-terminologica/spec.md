# Spec Delta

## MODIFIED Requirements

### Requirement: Comando único do controle terminológico
`termos validar` SHALL ser o único comando do passo e percorrer, numa execução, duas etapas.
A etapa 1, do quadro completo, reúne consistência do quadro, padronização da forma e
completude de idiomas. A etapa 2, dos vocabulários controlados, reúne busca de descritor e
sinônimo, termos em outros idiomas, gravação e aplicação ao quadro. A listagem fecha a
execução. Sem parâmetro ou com `--listar`, SHALL listar sem rede e sem gravar; com
`--gravar`, SHALL executar a etapa 2 só sem pendência na etapa 1. O comando MUST NOT exigir
sigla de instrumento.

#### Scenario: Sem parâmetro
- **WHEN** se executa `termos validar`
- **THEN** a saída traz as pendências sobre o registro vigente, inclusive as da etapa 1,
  nenhuma requisição de rede é feita e nenhum arquivo é alterado

#### Scenario: Listar explícito
- **WHEN** se executa `termos validar --listar`
- **THEN** o resultado é o mesmo da execução sem parâmetro

#### Scenario: Gravar
- **WHEN** se executa `termos validar --gravar` e a etapa 1 não tem pendência
- **THEN** os termos sem consulta são consultados, o registro é regravado sincronizado com o
  quadro, as ações sobre o quadro são aplicadas ao protocolo e a listagem é impressa ao fim

#### Scenario: Gravar com pendência na etapa 1
- **WHEN** se executa `termos validar --gravar` e a célula `en` de "Termos sinônimos ou
  relacionados" do CT1 está vazia, com termo em `pt` na mesma linha
- **THEN** nenhuma requisição é feita, o registro e o protocolo ficam idênticos, a listagem
  nomeia a célula pendente e diz que a etapa 2 aguarda a decisão do ReT, e o código é
  REPROVADO

### Requirement: Listagem só das pendências
A listagem SHALL trazer uma linha de resumo e só o que está pendente: o que reprova, as
células pendentes de idioma, os pareceres a dar, os termos aguardando consulta, a validação
manual, os congelados em instrumento retirado, os termos a adotar, as ações sobre o quadro e
as propostas de padronização. De cada termo, SHALL mostrar só o primeiro dos termos
recomendados, com a contagem dos demais, que ficam no registro. Sem pendência, SHALL dizer
"Nada pendente".

#### Scenario: Termo sem pendência
- **WHEN** um termo tem consulta e parecer, e a linha dele confere com a recomendação
- **THEN** o termo não aparece na listagem

#### Scenario: Parecer a dar com várias sugestões
- **WHEN** `educational` está sem parecer, com várias sugestões no registro
- **THEN** a listagem mostra o termo com a primeira sugestão e a contagem das demais, e a
  lista inteira continua no registro

#### Scenario: Sigla recusada
- **WHEN** se executa `termos validar unesco`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

#### Scenario: Célula pendente de idioma listada
- **WHEN** a célula `es` de "Termos sinônimos ou relacionados" do CT2 está vazia e a de `pt`
  traz `educacional`
- **THEN** a listagem nomeia CT2, a linha e `es` entre as pendências da etapa 1, e declara que
  a completude é conferida por célula

### Requirement: Padronização da forma proposta
A fase de padronização SHALL relatar, por CT e idioma, os termos cuja forma destoa das
demais em hífen ou caixa, com a forma proposta, e todo termo flexionado, com a forma base
recomendada, qualquer que seja o número dos demais termos. A forma base SHALL vir das regras
e exceções de flexão do projeto; onde forem indecidíveis, o termo não é relatado. A proposta
MUST NOT reprovar nem alterar o quadro.

#### Scenario: Plural entre singulares
- **WHEN** o CT1 pt traz `ontologias` ao lado de termos no singular
- **THEN** a listagem recomenda a forma base `ontologia`, e nada é reprovado nem gravado

#### Scenario: Plural sem maioria no singular
- **WHEN** a célula traz só `ontologias` e `taxonomias`
- **THEN** a listagem recomenda `ontologia` e `taxonomia`

#### Scenario: Termo na forma base
- **WHEN** a célula traz só `ontologia` e `taxonomia`
- **THEN** a fase não relata termo por número

#### Scenario: Hífen divergente
- **WHEN** o mesmo CT e idioma trazem `ensino-aprendizagem` e `ensino aprendizagem`
- **THEN** a listagem aponta as duas formas e propõe uma delas

#### Scenario: Número indecidível
- **WHEN** as regras de flexão não decidem o número de um termo
- **THEN** a fase não relata o termo por número

## ADDED Requirements

### Requirement: Quadro na forma sem flexão
O quadro SHALL priorizar a forma sem flexão. O plural MUST NOT ser exigido no quadro: é
derivado por base, na composição de cada base (adaptador e procedimento), e a sincronia dos
procedimentos com o quadro é conferida por `documentos conferir`, e não por `termos validar`.

#### Scenario: Plural derivado por base
- **WHEN** o CT1 pt traz `taxonomia`
- **THEN** `termos validar` não pede `taxonomias`, e a forma plural, quando a base a usa, sai
  da composição da base

#### Scenario: Procedimento defasado
- **WHEN** o procedimento de uma base difere da geração
- **THEN** a defasagem é relatada por `documentos conferir`, e a listagem de `termos validar`
  não a traz

### Requirement: Completude de idiomas na etapa 1
A língua nativa SHALL ser o primeiro idioma do cabeçalho do quadro. Célula vazia de outro
idioma, numa linha cuja célula nativa tem termo, MUST ser pendência da etapa 1, nas três
linhas do CT. A célula com termo ou com o marcador "sem equivalente" MUST NOT ser pendência.
A conferência é por célula e MUST NOT parear termos; a listagem SHALL declarar esse limite.

#### Scenario: Linha nativa vazia
- **WHEN** a célula `pt` de "Termos sinônimos ou relacionados" de um CT está vazia, e as de
  `en` e `es` também
- **THEN** nenhuma das três células é pendência de idioma

#### Scenario: Termo livre sem versão
- **WHEN** a célula `es` de "Termo livre" do CT2 está vazia e a de `pt` traz
  `ensino-aprendizagem`
- **THEN** a célula é pendência da etapa 1

#### Scenario: Marcador sem equivalente
- **WHEN** o ReT põe o marcador "sem equivalente" na célula `en` de "Termos sinônimos ou
  relacionados" do CT4
- **THEN** a célula deixa de ser pendência de idioma

#### Scenario: Célula preenchida sem versão de cada termo
- **WHEN** a célula `pt` tem três termos e a de `en`, na mesma linha, tem um
- **THEN** a célula não é pendência, e a listagem declara que a completude não verifica cada
  termo

### Requirement: Reprovação da consistência do quadro bloqueia a etapa 2
A reprovação da consistência que depende só do quadro (repetição, linha única e atribuição
única) MUST ser pendência da etapa 1 e impedir a etapa 2 do `--gravar`. A que depende do
registro (dessincronia e divergência estrita), que a etapa 2 corrige, a divergência só
relatada e a padronização MUST NOT bloquear.

#### Scenario: Consistência reprovada
- **WHEN** um termo consta de duas linhas do mesmo CT e idioma e se executa `termos validar
  --gravar`
- **THEN** nenhuma requisição é feita, nada é gravado, e o código é REPROVADO

#### Scenario: Versão recém-incluída
- **WHEN** o ReT inclui uma versão nova na célula `en` de um CT, o registro ainda não tem a
  tabela dela e se executa `termos validar --gravar`
- **THEN** a dessincronia não bloqueia, a etapa 2 corre e a versão é consultada

#### Scenario: Padronização não bloqueia
- **WHEN** a única observação da etapa 1 é a proposta de `ontologia` para `ontologias`
- **THEN** o `--gravar` executa a etapa 2

### Requirement: Conferência efêmera da versão
`termos validar --versao FACETA IDIOMA TERMO...` SHALL consultar cada candidato nos
instrumentos `Automático` da faceta que cobrem o idioma, com a precedência, a pré-checagem e a
interrupção por fonte externa da busca, e imprimir por candidato o instrumento, o termo
encontrado e a linha sugerida. MUST NOT gravar o registro nem o protocolo, e MUST NOT
depender da etapa 1.

#### Scenario: Candidato descritor
- **WHEN** `teaching methods` é conferido em FCT3 `en` e o ERIC o devolve como rótulo
  preferido
- **THEN** a saída sugere "Descritores correspondentes", e o registro e o protocolo ficam
  idênticos

#### Scenario: Candidato entrada não preferida
- **WHEN** o candidato casa com entrada não preferida que remete a um preferido
- **THEN** a saída sugere "Termos sinônimos ou relacionados" e nomeia o preferido

#### Scenario: Candidato sem casamento exato
- **WHEN** nenhum instrumento casa o candidato exatamente
- **THEN** a saída não sugere linha, mostra as sugestões por prefixo como informação e diz
  que a ausência é da consulta, que é pela forma, e não do conceito

#### Scenario: Candidato já no quadro
- **WHEN** o candidato já consta do quadro de alguma faceta no mesmo idioma
- **THEN** a saída nomeia a faceta e a linha em que ele está

#### Scenario: Idioma sem instrumento automático
- **WHEN** a faceta não tem instrumento `Automático` no idioma
- **THEN** a saída diz que a validação é manual, nenhuma requisição é feita, e nenhuma linha
  é sugerida

#### Scenario: Candidato flexionado
- **WHEN** o candidato conferido é `learning environments`
- **THEN** a saída recomenda a forma base `learning environment`

#### Scenario: Fonte externa falha
- **WHEN** o serviço responde HTTP 429 durante a conferência
- **THEN** a execução termina com FONTE_EXTERNA, sem nova tentativa e sem gravar

### Requirement: Argumentos da conferência da versão
O `--versao` SHALL exigir faceta da tabela de facetas, idioma do cabeçalho diferente do
nativo e ao menos um termo, e MUST NOT ser combinado com `--gravar` nem com `--listar`.
Argumento fora disso MUST terminar com USO, sem requisição. A ajuda de `termos validar`
SHALL mostrar o `--versao` e dizer que ele não grava.

#### Scenario: Idioma nativo
- **WHEN** se executa `termos validar --versao FCT3 pt "prática docente"`
- **THEN** a saída tem o código USO, e nenhuma requisição é feita

#### Scenario: Combinado com gravar
- **WHEN** se executa `termos validar --gravar --versao FCT3 en "teaching methods"`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

#### Scenario: Ajuda
- **WHEN** se executa `termos validar -h`
- **THEN** a ajuda mostra `--versao FACETA IDIOMA TERMO...` e diz que nada é gravado

### Requirement: Termo livre sem recomendação
Nenhuma saída de `termos validar`, inclusive a do `--versao`, MUST sugerir "Termo livre" como
linha de um termo em qualquer idioma. "Termo livre" é linha de responsabilidade do ReT.

#### Scenario: Candidato sem autoridade
- **WHEN** o `--versao` confere um candidato que nenhum instrumento casa
- **THEN** a saída não sugere linha alguma, nem "Termo livre"

### Requirement: Autoteste da trava e da versão
O autoteste SHALL verificar, sobre quadros e respostas em memória:

- que a célula vazia de outro idioma bloqueia a etapa 2;
- que o marcador libera a célula;
- que a reprovação da consistência do quadro bloqueia, e a dessincronia do registro e a
  padronização não;
- que o `--versao` não grava, não sugere "Termo livre" e não sugere linha por prefixo.

Cada regra MUST ter um caso que falha quando ela é desligada.

#### Scenario: Trava desligada
- **WHEN** o `--gravar` consulta com célula pendente de idioma
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Versão gravada
- **WHEN** o `--versao` altera o registro ou o protocolo
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Linha por prefixo
- **WHEN** o `--versao` sugere linha para candidato só com sugestões por prefixo
- **THEN** o autoteste falha, nomeando o caso
