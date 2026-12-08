# Spec Delta

## ADDED Requirements

### Requirement: Manifesto na falha de fonte externa
Quando a consulta dos termos pendentes do `termos buscar --gravar` for interrompida por fonte
externa, o comando SHALL gravar, sob `[dados] temporarios`, um arquivo Markdown
`consulta_manual_termos_<AAAAMMDD-HHMMSS>.md`, antes de terminar com FONTE_EXTERNA. O arquivo
MUST ser passivo: nenhuma requisição nova, nenhuma nova tentativa e nenhum navegador aberto; o
código de saída MUST continuar FONTE_EXTERNA. Somente o `termos buscar --gravar` grava esse
manifesto.

#### Scenario: Falha no terceiro termo
- **WHEN** o terceiro termo falha por erro de rede e os dois primeiros já foram gravados
- **THEN** o manifesto é gravado, nenhuma quarta requisição é feita, os dois primeiros
  continuam gravados e o comando termina com FONTE_EXTERNA

#### Scenario: Nenhuma falha
- **WHEN** todos os termos pendentes são consultados sem falha
- **THEN** nenhum manifesto é gravado

#### Scenario: Plano sem gravação
- **WHEN** `termos buscar` é executado sem `--gravar`
- **THEN** nenhuma requisição é feita e nenhum manifesto é gravado

#### Scenario: Outro comando que consulta
- **WHEN** `termos validar --gravar` ou `versoes validar` falha por fonte externa
- **THEN** nenhum manifesto de consulta manual é gravado

### Requirement: Conteúdo do manifesto
O cabeçalho SHALL nomear o comando, a data e hora, a causa, o termo e o instrumento
interrompidos, quantos termos foram gravados e quantos ficaram sem consulta. As requisições SHALL
vir com termo, faceta, idioma, instrumento, tarefa e URL; a interrompida primeiro, e as demais na
ordem em que o comando as faria. A consulta por prefixo (`suggestDetails`) SHALL aparecer como
alternativa para o caso de não haver casamento exato. Termo já gravado antes da interrupção MUST
NOT constar do arquivo.

#### Scenario: Requisição interrompida e seguintes
- **WHEN** a falha ocorre no terceiro termo
- **THEN** o manifesto traz a URL que falhou e os termos restantes, na ordem do quadro e da
  tabela de instrumentos, e não traz os termos já gravados

#### Scenario: Prefixo como alternativa
- **WHEN** o termo não tem casamento exato na consulta principal
- **THEN** o manifesto traz a consulta por prefixo como alternativa, sem apresentá-la como
  recomendação

### Requirement: Aviso de restrição no manifesto
Quando a causa da falha for HTTP 403, HTTP 429 ou captcha, o cabeçalho do manifesto SHALL dizer
que a execução manual só deve ocorrer depois de cessada a restrição.

#### Scenario: Bloqueio ou limite
- **WHEN** a falha é HTTP 429 ou captcha
- **THEN** o cabeçalho avisa que a execução manual só ocorre depois de cessada a restrição, e
  nenhuma nova tentativa é feita pelo comando

### Requirement: Falha ao gravar o manifesto
Se o manifesto não puder ser gravado, o comando SHALL terminar com FONTE_EXTERNA, nomear a causa
original e a falha ao gravar o arquivo, sem mascarar o erro original.

#### Scenario: Arquivo não pode ser gravado
- **WHEN** o arquivo não pode ser criado em `[dados] temporarios`
- **THEN** o comando termina com FONTE_EXTERNA, nomeia a causa original e a falha do manifesto,
  e o registro já gravado permanece

### Requirement: Consulta manual do termo interrompido
O pesquisador MAY preencher à mão, na tabela do termo interrompido por fonte externa, os campos
do script (`consultado_em`, `termos_localizados`, `termo_recomendado` e `recomendacao`) com o
resultado da consulta feita no navegador, e MUST gravar `origem_da_consulta = "manual"`. O
preenchimento MUST respeitar os mesmos domínios e as mesmas regras de cálculo da consulta
automática. O termo com `consultado_em` fica congelado e não é reconsultado.

#### Scenario: Consulta manual aceita
- **WHEN** o pesquisador preenche os campos do script do termo interrompido e grava
  `origem_da_consulta = "manual"` com `consultado_em`
- **THEN** a leitura aceita a tabela, o termo fica congelado, e o `termos buscar --gravar`
  seguinte não o consulta

#### Scenario: Reconsulta
- **WHEN** o pesquisador apaga os campos do script para reconsultar o termo
- **THEN** apaga também `origem_da_consulta`, porque a origem sem `consultado_em` reprova

### Requirement: Visibilidade e ações do termo manual
A listagem de `termos validar` SHALL nomear a consulta manual. O `termos validar --gravar` SHALL
aplicar ao termo manual as mesmas ações de qualquer termo consultado.

#### Scenario: Termo manual na listagem
- **WHEN** a listagem mostra um termo com `origem_da_consulta = "manual"`
- **THEN** ela nomeia a consulta manual, sem confundi-la com a consulta automática

#### Scenario: Ações do termo manual
- **WHEN** o termo manual tem `aceite_ReT = true` e `termo_adotado` diferente do termo do quadro
- **THEN** o `termos validar --gravar` aplica ao quadro a substituição, como em qualquer termo
  consultado

### Requirement: Domínio e escrita da origem da consulta
O campo `origem_da_consulta` SHALL ter o domínio `"automática"`, `"manual"` ou vazio/ausente.
`"automática"` SHALL ser escrita pelo script em toda consulta automática; `"manual"`, pelo
pesquisador, só no termo interrompido. Valor fora do domínio MUST reprovar com DADOS, nomeando a
tabela e o valor.

#### Scenario: Origem automática
- **WHEN** o script consulta um termo com sucesso
- **THEN** a tabela traz `consultado_em` e `origem_da_consulta = "automática"`

#### Scenario: Origem fora do domínio
- **WHEN** uma tabela traz `origem_da_consulta` com valor diferente de `"automática"`,
  `"manual"` e vazio
- **THEN** a leitura reprova com DADOS, nomeando a tabela e o valor

### Requirement: Origem exigida com consulta
A presença de `origem_da_consulta` sem `consultado_em` MUST reprovar com DADOS, nomeando a
tabela. Tabela anterior com `consultado_em` e sem o campo SHALL ser lida como automática e
preservada, e a sincronização SHALL preservar o campo.

#### Scenario: Origem sem consulta
- **WHEN** uma tabela traz `origem_da_consulta` e não traz `consultado_em`
- **THEN** a leitura reprova com DADOS, nomeando a tabela

#### Scenario: Layout anterior
- **WHEN** uma tabela traz `consultado_em` e não traz `origem_da_consulta`
- **THEN** a leitura a trata como consulta automática, e a sincronização preserva os demais
  campos

#### Scenario: Sincronização
- **WHEN** o registro é sincronizado com o quadro
- **THEN** `origem_da_consulta` da tabela que permanece é preservada

## MODIFIED Requirements

### Requirement: Registro por termo em TOML
O registro SHALL ser um único TOML, no caminho de `[dados] validacao`, com uma tabela
`[[termos]]` por termo do quadro, identificada por `faceta`, `idioma` e `termo_informado`. Os
campos do script SHALL ser `consultado_em`, `origem_da_consulta`, `termos_localizados`,
`termo_recomendado` e `recomendacao`, nessa ordem; os do pesquisador, `recusa_padronizacao`,
`termo_adotado` e `aceite_ReT`, este por último. `origem_da_consulta` SHALL ser escrito pelo
script (`"automática"`) ou pelo pesquisador (`"manual"`, só no termo interrompido). `aceite_ReT`
SHALL ser booleano ou vazio, e o vazio ou a ausência significam sem decisão. A leitura SHALL
aceitar o layout anterior e convertê-lo em memória: `termo` → `termo_informado`,
`termos_recomendados` → `termos_localizados`, `parecer_ReT = ok`/`não` → `aceite_ReT =
true`/`false`, e valor vazio → ausente; o primeiro `--gravar` SHALL regravar o arquivo no layout
novo, preservando os demais campos. Nome antigo e nome novo na mesma tabela, campo desconhecido,
campo retirado (`instrumento`, `termo_encontrado`, `encontrados`), identificação ausente ou
chave repetida MUST reprovar, nomeando a tabela.

#### Scenario: Termo com descritor
- **WHEN** `teaching methods` (FCT3, en) foi consultado e a UNESCO o devolveu como preferido
- **THEN** a tabela traz `termos_localizados = ["Teaching methods (unesco)"]`,
  `recomendacao = "descritor"`, `termo_recomendado = "Teaching methods"`, `consultado_em`,
  `origem_da_consulta = "automática"`, `aceite_ReT` ausente e `termo_adotado = ""`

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
