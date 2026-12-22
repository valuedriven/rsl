# metadados-das-sementes Specification

## Purpose
Obter, guardar e usar os dados bibliográficos e textuais das sementes a partir da coleção
do Zotero e da OpenAlex, ligados ao arquivo de sementes pelo DOI, de modo reprodutível e
sem acesso ao vivo nos comandos de análise.

## Requirements

### Requirement: Caches das sementes na pasta de temporários
A cópia da coleção (`[temporarios] zotero`), as respostas da OpenAlex e do Crossref (`[temporarios] metadados`) e os pontos de restauração (`[temporarios] restauracao`) SHALL ficar dentro da pasta de
`[temporarios] pasta`, fora do controle de versão e regeneráveis a partir do Zotero e das
fontes. A configuração MUST reprovar com CONFIGURACAO, nomeando a chave, quando uma delas
aponta caminho fora dessa pasta.

#### Scenario: Cópia em data/
- **WHEN** `[temporarios] zotero = "data/zotero_sementes.json"` e `[temporarios] pasta = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[temporarios] zotero`

#### Scenario: Respostas na evidência versionada
- **WHEN** `[temporarios] metadados = "data/evidencia"` e `[temporarios] pasta = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[temporarios] metadados`

#### Scenario: Caches dentro da pasta
- **WHEN** `[temporarios] zotero`, `[temporarios] metadados` e `[temporarios] restauracao` apontam caminhos
  dentro de `[temporarios] pasta`
- **THEN** a configuração não reprova por essas chaves

### Requirement: Cópia da coleção do Zotero
A etapa de cópia de `sementes sincronizar --gravar` SHALL ler, pela via de acesso de `[zotero] acesso`, os itens de topo da
coleção configurada em `[zotero]` e gravar a resposta bruta no arquivo de `[temporarios] zotero`,
dentro da pasta de temporários, com a biblioteca, a coleção, a versão da biblioteca, a via
usada e a data e hora da leitura.
Antes de gravar, a etapa SHALL relatar os itens acrescentados, os retirados e os campos
alterados em relação à cópia anterior.

#### Scenario: Primeira cópia
- **WHEN** se executa `sementes sincronizar --gravar` sem cópia anterior
- **THEN** a resposta bruta da coleção fica gravada em `[temporarios] zotero`, com a data e hora da leitura, e o relato lista todos os itens como acrescentados

#### Scenario: Item alterado no Zotero
- **WHEN** o título de um item mudou no Zotero desde a cópia anterior
- **THEN** o relato nomeia o DOI do item, o campo `titulo` e os dois valores antes de gravar a nova cópia

#### Scenario: Cópia pela via local
- **WHEN** `[zotero] acesso = "local"` e se executa `sementes sincronizar --gravar`
- **THEN** a cópia gravada registra a via `local`, e a diferença para uma cópia anterior lida
  pela via `web` se relata pelos mesmos campos

#### Scenario: Cópia fora do controle de versão
- **WHEN** se executa `sementes sincronizar --gravar` com a configuração padrão
- **THEN** a cópia fica em `[temporarios] pasta`, e nada se grava em pasta versionada

### Requirement: Cópia das sementes renovada pelas análises
Todo subcomando que usa as sementes SHALL, por padrão, ler a coleção de sementes viva do
Zotero, pela via de `[zotero] acesso`; com `--copia`, SHALL ler o instantâneo de
`[temporarios] zotero`, sem acesso à rede. O instantâneo SHALL ser produzido só pela etapa de
cópia de `sementes sincronizar --gravar`, e as análises MUST NOT criá-lo, baixá-lo ou
regravá-lo. Ausente ou ilegível o instantâneo no modo `--copia`, o subcomando MUST sair com
DADOS, nomeando `sementes sincronizar --gravar`; instantâneo de outra biblioteca ou coleção
MUST sair com DADOS, nomeando as duas. Falhando o acesso no padrão, o subcomando MUST sair com
FONTE_EXTERNA, nomeando a via e a coleção, sem nova tentativa e sem cair no instantâneo. Todos
SHALL imprimir a origem e a data e hora da leitura: a coleção viva, com via, coleção e versão,
ou o instantâneo, com via e data e hora da cópia. Com `[temporarios] usar_cache` verdadeira, o subcomando SHALL partir do instantâneo e conferi-lo e renová-lo pelas exigências "Cópia local conferida e renovada" e "Cópia local sem Zotero" de `cache-local`; nesse modo, e só nele, a análise regrava o instantâneo obsoleto ou ausente, pela etapa de cópia de `sementes sincronizar`, sem as etapas encadeadas.

#### Scenario: Sem rede
- **WHEN** se executa `protocolo validar --sementes --copia` sem acesso à rede e com o instantâneo
  presente
- **THEN** o comando termina normalmente e informa a via e a data e hora da cópia usada

#### Scenario: Cópia ausente
- **WHEN** o arquivo de `[temporarios] zotero` não existe e se executa um subcomando com
  `--copia`
- **THEN** o subcomando sai com o código DADOS e a mensagem indica `sementes sincronizar
  --gravar`

#### Scenario: Recuperação com cópia renovada
- **WHEN** o título de uma semente mudou no Zotero e o instantâneo é regravado por `sementes
  sincronizar --gravar` antes de `indicadores medir --recuperacao --copia`
- **THEN** a medição usa o título atual do instantâneo

#### Scenario: Leitura viva padrão
- **WHEN** o Zotero responde e se executa `protocolo validar --sementes` sem `--copia`
- **THEN** as sementes são lidas da coleção viva, e nenhum arquivo de `[temporarios] zotero` é
  criado ou alterado

#### Scenario: Leitura viva com Zotero indisponível
- **WHEN** o Zotero não responde e se executa um subcomando sem `--copia`
- **THEN** o subcomando sai com FONTE_EXTERNA, nomeando a via e a coleção, nada é calculado, e
  o instantâneo existente não é usado

#### Scenario: Análise não regrava o instantâneo
- **WHEN** se executa uma análise com o instantâneo presente, no padrão ou com `--copia`
- **THEN** o arquivo de `[temporarios] zotero` e o marcador permanecem como estavam

### Requirement: Campos extraídos do item do Zotero
A leitura SHALL extrair de cada item lido das sementes, vivo ou do instantâneo, sem
transcrição: autores (criadores do tipo autor, na ordem do item), ano (da data interpretada
pelo Zotero), título, veículo (título da publicação, dos anais ou do livro, conforme o tipo do
item), volume, número, páginas, DOI (do campo DOI ou, na falta, da linha `DOI:` do campo
extra), resumo e palavras-chave (as etiquetas do item).

#### Scenario: Trabalho em anais
- **WHEN** o item é do tipo trabalho em anais
- **THEN** o veículo da semente é o título dos anais do item

#### Scenario: DOI no campo extra
- **WHEN** o item não tem o campo DOI preenchido e o campo extra traz `DOI: 10.5771/9783956507762-484`
- **THEN** o DOI do item é `10.5771/9783956507762-484`

#### Scenario: Item sem título
- **WHEN** o item casado com uma semente tem título vazio, nenhum autor ou nenhum ano
- **THEN** a leitura reprova, citando o `id` da semente, o DOI e a chave do item

### Requirement: Chave da API web fora do projeto
Quando a via de acesso é `web`, o acesso à API web do Zotero SHALL usar a chave da variável
de ambiente `ZOTERO_API_KEY` ou, na falta dela, a da linha `ZOTERO_API_KEY=` do `.env` da raiz
do projeto. O `.env` MUST ser recusado com CONFIGURACAO quando o `.gitignore` não o listar. A
chave MUST NOT ser gravada em arquivo versionado nem impressa; em relato, só os quatro
últimos caracteres podem aparecer.

#### Scenario: Chave no .env
- **WHEN** `ZOTERO_API_KEY` não está definida e o `.env` listado no `.gitignore` traz a linha
  da chave
- **THEN** `sementes sincronizar` usa a chave do `.env`

#### Scenario: .env fora do .gitignore
- **WHEN** o `.env` traz a chave e o `.gitignore` não o lista
- **THEN** `sementes sincronizar` sai com CONFIGURACAO, nomeando o `.gitignore`, sem imprimir a chave

#### Scenario: Variável ausente
- **WHEN** `[zotero] acesso = "web"` e se executa `sementes sincronizar` sem `ZOTERO_API_KEY`
  definida e sem `.env`
- **THEN** a saída tem o código CONFIGURACAO, e nenhum outro subcomando deixa de funcionar por isso

#### Scenario: Chave não impressa
- **WHEN** qualquer subcomando que acessa o Zotero termina, com sucesso ou com erro
- **THEN** a saída e os arquivos gravados não contêm a chave inteira

### Requirement: Consulta à OpenAlex por DOI
A etapa de metadados de `sementes sincronizar --gravar` SHALL consultar a OpenAlex pelo DOI de cada semente ainda sem
resultado registrado, uma consulta por vez, e gravar a resposta bruta na subpasta `openalex/` de `[temporarios] metadados`, num arquivo
cujo nome deriva do DOI normalizado. A consulta MUST NOT enviar e-mail nem identificação pessoal do
pesquisador.

#### Scenario: Resposta gravada
- **WHEN** a OpenAlex responde 200 para o DOI de uma semente
- **THEN** a resposta bruta fica gravada no arquivo do DOI, e o relato informa se ela traz resumo e quantas palavras-chave

#### Scenario: DOI sem registro
- **WHEN** a OpenAlex responde 404 para um DOI
- **THEN** nenhuma resposta se grava para esse DOI, só o marcador do 404 com a data e hora, a semente aparece como "sem registro na OpenAlex" e a consulta segue para o DOI seguinte

#### Scenario: Só as pendentes
- **WHEN** se executa `sementes sincronizar --gravar` e alguns DOIs já têm resposta ou marcador de 404
- **THEN** só os DOIs sem resultado registrado são consultados

#### Scenario: Cache ausente
- **WHEN** a pasta de `[temporarios] metadados` não existe e se executa `sementes sincronizar --gravar`
- **THEN** a pasta é criada, e todos os DOIs são consultados

### Requirement: Parada na OpenAlex sem nova tentativa
Diante de uma resposta da OpenAlex diferente de 200 e 404, ou de um erro de rede,
a etapa de metadados de `sementes sincronizar --gravar` SHALL interromper as consultas restantes sem nova tentativa
e relatar o DOI e a resposta, e as etapas seguintes MUST NOT rodar.

#### Scenario: Limite excedido
- **WHEN** a OpenAlex responde 429 na quinta consulta
- **THEN** as consultas restantes não se fazem, as quatro respostas anteriores ficam gravadas e a saída nomeia o DOI e o código 429

### Requirement: Resumo complementar pelo Crossref
A etapa de complemento do resumo de `sementes sincronizar --gravar`, depois da de metadados, SHALL consultar o
Crossref, uma consulta por vez e com
as mesmas regras de parada da OpenAlex, só para as sementes sem resumo em fonte nenhuma: sem
resumo na resposta da OpenAlex (ou com o marcador do 404) e sem resumo no item da cópia da
coleção. A resposta bruta SHALL ser gravada na subpasta `crossref/` de `[temporarios] metadados`,
com nome derivado do DOI. A consulta ao Crossref MUST NOT ser feita automaticamente depois de erro, bloqueio ou
limite da OpenAlex.

#### Scenario: Semente sem resumo na OpenAlex
- **WHEN** a resposta da OpenAlex de uma semente não traz resumo e o item do Zotero também não
- **THEN** a etapa de complemento do resumo consulta o Crossref para esse DOI e grava a resposta

#### Scenario: Erro na OpenAlex
- **WHEN** a etapa de metadados é interrompida por erro de rede na OpenAlex
- **THEN** nenhuma consulta ao Crossref é feita nessa execução

### Requirement: Pendência de dados das sementes calculada das fontes
`projeto mostrar --pendencias` SHALL relatar, por semente e sem reprovar, calculando das respostas
gravadas no cache, dos marcadores de 404 e da cópia: "sem resposta da OpenAlex (não
consultada ou interrompida)", "sem registro na OpenAlex" e "resumo ausente em todas as
fontes", esta com a indicação de que o pesquisador preenche o resumo no Zotero. As pendências
que dependem da OpenAlex SHALL ser relatadas só quando o cache tem resultado da OpenAlex de
alguma semente; sem nenhum, só valem as calculadas da cópia.

#### Scenario: Consulta interrompida
- **WHEN** a consulta à OpenAlex foi interrompida antes do DOI de uma semente
- **THEN** `projeto mostrar --pendencias` relata a semente como sem resposta da OpenAlex, e não como sem registro nem como sem resumo

#### Scenario: Último recurso
- **WHEN** nem a OpenAlex, nem o Crossref, nem o item do Zotero trazem resumo para uma semente
- **THEN** `projeto mostrar --pendencias` relata "resumo ausente em todas as fontes", indicando o preenchimento no Zotero pelo pesquisador

#### Scenario: Cache das respostas ausente
- **WHEN** o cache de `[temporarios] metadados` não tem resultado da OpenAlex de semente nenhuma e o
  item do Zotero de uma semente tem resumo
- **THEN** `projeto mostrar --pendencias` não relata pendência da OpenAlex para semente nenhuma, nem
  pendência de resumo para essa semente

### Requirement: Complemento sem respostas no cache
Quando o cache de `[temporarios] metadados` não tem resultado da OpenAlex nem do Crossref para
nenhuma semente, a etapa de complemento SHALL relatar a falta das respostas, indicando
`sementes sincronizar --gravar`, e MUST NOT gravar resumo nem palavras-chave no Zotero. A
retirada da coleção não depende das respostas: é do alinhamento, que a faz antes das etapas
encadeadas.

#### Scenario: Clone novo
- **WHEN** a cópia da coleção existe, o cache de `[temporarios] metadados` não existe e a etapa de
  complemento roda sem resultado das fontes
- **THEN** a saída indica `sementes sincronizar --gravar`, e nenhum item do Zotero muda

#### Scenario: Retirada sem cache
- **WHEN** o cache de `[temporarios] metadados` não existe, um item da coleção está fora do arquivo de
  sementes e se executa `sementes sincronizar --gravar`
- **THEN** o alinhamento tira o item da coleção, que continua na biblioteca, e nenhum resumo
  nem etiqueta é gravado nele

### Requirement: Plano de complemento do Zotero
A etapa de complemento de `sementes sincronizar --gravar` SHALL imprimir, por item, o que grava
no Zotero a partir das respostas da OpenAlex, do Crossref e da cópia da coleção. O plano se
limita aos campos de `[metadados] campos` e a itens em que o campo está vazio:
- o resumo da OpenAlex ou, na falta dele, o do Crossref;
- as palavras-chave da OpenAlex, só no item sem nenhuma etiqueta;
- o idioma da OpenAlex.

Campo fora de `[metadados] campos` MUST NOT entrar no plano. Sem `--gravar`,
`sementes sincronizar` MUST NOT rodar a etapa de complemento nem gravar nada.

#### Scenario: Resumo já preenchido
- **WHEN** o item já tem resumo e a OpenAlex traz outro
- **THEN** o plano não inclui o resumo desse item

#### Scenario: Sem --gravar
- **WHEN** se executa `sementes sincronizar` sem `--gravar`
- **THEN** o plano do alinhamento é impresso, a etapa de complemento não roda e nenhum item do
  Zotero muda

#### Scenario: Campo fora da configuração
- **WHEN** `[metadados] campos = ["resumo"]` e a OpenAlex traz palavras-chave para uma semente
  sem etiqueta
- **THEN** o plano de complemento não acrescenta etiquetas a esse item

### Requirement: Ponto de restauração antes da escrita no Zotero
Antes da primeira gravação da etapa de complemento de `sementes sincronizar --gravar`, a etapa
SHALL guardar a cópia
corrente da coleção na pasta de `[temporarios] restauracao`, num arquivo com a data e hora no nome,
e imprimir o caminho. Sem gravação, nenhum ponto de restauração SHALL ser criado.

#### Scenario: Gravação com plano
- **WHEN** a etapa de complemento roda com algo a gravar
- **THEN** a cópia corrente fica guardada em `[temporarios] restauracao` antes do primeiro pedido de
  escrita ao Zotero, e a saída nomeia o arquivo

#### Scenario: Plano vazio ou sem --gravar
- **WHEN** se executa `sementes sincronizar` sem `--gravar`, ou a etapa de complemento roda
  sem nada a gravar
- **THEN** nenhum arquivo é criado em `[temporarios] restauracao`

### Requirement: Gravação no Zotero só acrescenta
A etapa de complemento de `sementes sincronizar --gravar` SHALL aplicar o plano item a item,
com controle de versão do item, sem apagar etiqueta nem sobrescrever resumo ou idioma. A cada
item gravado, SHALL acrescentar ao `Extra` a linha de proveniência do complemento. Conflito
de versão, limite de uso ou pedido de espera do Zotero SHALL interromper a gravação sem nova
tentativa. Ao terminar, a etapa SHALL regravar a cópia da coleção.

#### Scenario: Conflito de versão
- **WHEN** o item foi alterado no Zotero depois da cópia e a gravação recebe conflito de versão
- **THEN** a gravação para nesse item, os itens anteriores ficam gravados e a saída nomeia o DOI e pede um novo `sementes sincronizar --gravar`

#### Scenario: Etiquetas existentes preservadas
- **WHEN** um item com 15 etiquetas tem resposta da OpenAlex com 5 palavras-chave
- **THEN** o item continua com as mesmas 15 etiquetas, porque a OpenAlex só preenche
  palavras-chave em branco

### Requirement: Ensaio seco por campo
`termos ensaiar` SHALL procurar os termos de cada faceta no título, nas palavras-chave e
no resumo de cada semente, por frase inteira e sem distinguir acento nem caixa, e imprimir
cada termo encontrado com o campo onde apareceu. Os termos de cada faceta SHALL ser os da
STR, com as formas de plural que ela traz. O comando MUST NOT gravar arquivo.

#### Scenario: Termo só no resumo
- **WHEN** o termo `ontology` da faceta dos artefatos de representação e organização do
  conhecimento aparece no resumo e não aparece no título
- **THEN** o ensaio imprime `ontology` nessa faceta da semente com a marca do resumo

#### Scenario: Nada gravado
- **WHEN** se executa `termos ensaiar`
- **THEN** nenhum arquivo do projeto é criado ou alterado

#### Scenario: Plural no título
- **WHEN** a string da faceta do domínio educacional traz `"trilha de aprendizagem"` e
  `"trilhas de aprendizagem"`, e o título de uma semente diz "trilhas de aprendizagem"
- **THEN** o ensaio imprime `trilhas de aprendizagem` nessa faceta da semente com a marca do
  título, e essa faceta não aparece como alinhada sem termo

### Requirement: Campo ausente não é termo ausente
Quando a cópia não traz resumo ou palavras-chave de uma semente, `termos ensaiar` SHALL
marcar o campo como ausente para essa semente, separado do resultado sem termo.

#### Scenario: Semente sem resumo
- **WHEN** o item de uma semente não tem resumo
- **THEN** o ensaio marca "resumo ausente" para a semente, e a falta de termo no resumo não se apresenta como resultado

### Requirement: Faceta alinhada sem termo
`termos ensaiar` SHALL listar, para cada semente, as facetas presentes em
`alinhamento_facetas` sem nenhum termo da faceta em campo algum, como indício de lacuna de
vocabulário.

#### Scenario: Indício de lacuna
- **WHEN** a semente tem a faceta das práticas do processo de ensino-aprendizagem no alinhamento
  e nenhum termo dessa faceta no título, nas palavras-chave ou no resumo
- **THEN** o ensaio lista essa faceta da semente como faceta alinhada sem termo

### Requirement: Cobertura lexical em dry run pelas facetas âncora
`termos ensaiar` SHALL imprimir, sob o rótulo "cobertura lexical (dry run)", para cada faceta âncora e para a conjunção de todas as
âncoras, o número e a proporção de sementes com ao menos um termo da STR de cada faceta
exigida no título, nas palavras-chave ou no resumo, sobre todas as sementes, e a mesma conta
restrita ao título.

#### Scenario: Âncoras do protocolo atual
- **WHEN** o protocolo declara as facetas dos artefatos de representação e organização do
  conhecimento e do domínio educacional como âncoras
- **THEN** o ensaio imprime uma linha para a primeira faceta e uma para a conjunção das duas,
  cada uma com numerador, denominador e proporção

#### Scenario: Denominador é o conjunto inteiro
- **WHEN** uma semente não tem termo da STR de uma faceta exigida
- **THEN** ela entra no denominador da composição e não no numerador

#### Scenario: Conta pelos três campos e só pelo título
- **WHEN** a semente tem o termo da faceta apenas no resumo
- **THEN** ela entra na conta pelos três campos e não entra na conta só pelo título

#### Scenario: Semente fora da composição
- **WHEN** uma semente não satisfaz uma composição âncora
- **THEN** o relato a lista nessa composição e indica se ela está alinhada à faceta em
  `alinhamento_facetas`

#### Scenario: Distinção da aderência
- **WHEN** o ensaio imprime a cobertura lexical
- **THEN** toda linha da medida traz a marca "dry run", e o relato diz que ela é calculada
  sobre a cópia do Zotero, que não é a recuperação das sementes de `indicadores medir --recuperacao`,
  calculada nas exportações das bases, e que não se compara ao limiar de recuperação das
  sementes

#### Scenario: Composição de uma âncora
- **WHEN** só uma faceta âncora é exigida
- **THEN** a semente satisfaz a composição com ao menos um termo da STR dessa faceta em
  qualquer dos três campos

#### Scenario: Composição de todas as âncoras
- **WHEN** todas as facetas âncora são exigidas
- **THEN** a semente só satisfaz a composição se tiver ao menos um termo da STR de cada uma
  delas em qualquer dos três campos

### Requirement: Sincronização da coleção pelo arquivo de sementes
`sementes sincronizar` SHALL comparar o arquivo de sementes com a coleção de sementes lida do
Zotero pela via de `[zotero] acesso` e imprimir o plano por semente e por item: acrescentar
item da biblioteca, criar item, retirar da coleção, pendência. Sem `--gravar`, o comando MUST
NOT gravar nada no Zotero nem na cópia em `[temporarios] zotero`.

#### Scenario: Ensaio
- **WHEN** se executa `sementes sincronizar` sem `--gravar`, e o arquivo tem uma semente sem item na coleção
- **THEN** o plano nomeia a semente, o DOI e a ação prevista, nenhum item do Zotero muda e a cópia da coleção continua a mesma

#### Scenario: Coleção já alinhada
- **WHEN** todo DOI do arquivo tem um item na coleção e todo item da coleção tem DOI do arquivo
- **THEN** o plano diz que não há alinhamento a fazer

### Requirement: Arquivo de sementes da sincronização
`sementes sincronizar` SHALL ler o arquivo de `[protocolo] sementes` ou, com `--sementes
CAMINHO`, o arquivo indicado, e usar o mesmo arquivo em todas as etapas que encadeia. A
leitura SHALL aplicar o esquema do arquivo de sementes sem exigir item na cópia da coleção.
Arquivo fora do esquema MUST reprovar com PROTOCOLO_ILEGIVEL antes de qualquer pedido ao
Zotero ou a fonte externa.

#### Scenario: Arquivo indicado na linha de comando
- **WHEN** se executa `sementes sincronizar --sementes tmp/sementes_teste.toml`
- **THEN** o plano compara a coleção com as sementes desse arquivo, e não com as de `[protocolo] sementes`

#### Scenario: Semente nova ainda sem item
- **WHEN** o arquivo traz uma semente cujo DOI nenhum item da cópia tem
- **THEN** a leitura da sincronização aprova, e a semente entra no plano como sem item

#### Scenario: Arquivo fora do esquema
- **WHEN** uma semente do arquivo não traz `doi`
- **THEN** a saída tem o código PROTOCOLO_ILEGIVEL, nomeando a semente e o campo, e nenhum pedido sai ao Zotero

#### Scenario: Caminho inexistente
- **WHEN** se executa `sementes sincronizar --sementes nao_existe.toml`
- **THEN** a saída tem o código DADOS, nomeando o caminho, e nenhum pedido sai ao Zotero

### Requirement: Item da biblioteca procurado pelo DOI
Para cada semente sem item na coleção, o comando SHALL procurar o DOI entre os itens da
biblioteca da coleção de sementes, um pedido por semente, e casar pelo DOI normalizado, como a
leitura casa semente e item. Exatamente um item SHALL ser acrescentado à coleção, sem apagar
outra coleção do item. Mais de um item com o DOI MUST ficar como pendência, sem escolha.

#### Scenario: Item já na biblioteca
- **WHEN** uma semente tem DOI de um item que está na biblioteca e fora da coleção de sementes
- **THEN** com `--gravar`, o item passa a estar também na coleção de sementes, e nenhum item novo é criado

#### Scenario: Dois itens com o mesmo DOI
- **WHEN** a biblioteca tem dois itens com o DOI da semente
- **THEN** a semente fica como pendência, com as chaves dos dois itens, e nenhum é acrescentado nem criado

#### Scenario: Resultado da busca com DOI diferente
- **WHEN** a busca devolve um item cujo DOI normalizado não é o da semente
- **THEN** o item não conta como achado

### Requirement: Item criado pelo registro do DOI
Semente sem item na biblioteca SHALL ganhar item novo, na coleção de sementes, com os dados do
registro do DOI no Crossref ou, na falta dele, na OpenAlex: tipo, título, autores, ano,
veículo, volume, número, páginas e DOI. A resposta SHALL ir ao cache de `[temporarios] metadados`.
Registro sem título, autor ou ano MUST deixar pendência, sem criar item.

#### Scenario: Registro completo no Crossref
- **WHEN** a semente não tem item na biblioteca e o Crossref traz título, autores e ano
- **THEN** com `--gravar`, o item criado tem esses dados e o DOI, e está na coleção de sementes

#### Scenario: Sem registro no Crossref
- **WHEN** o Crossref responde 404 e a OpenAlex traz o registro
- **THEN** o item é criado com os dados da OpenAlex, e o relato nomeia a fonte usada

#### Scenario: Registro incompleto
- **WHEN** nem o Crossref nem a OpenAlex trazem o ano da semente
- **THEN** a semente fica como pendência, com o campo que falta, e nenhum item é criado

#### Scenario: Falha da fonte externa
- **WHEN** a consulta ao Crossref recebe erro diferente de 404
- **THEN** o comando sai com FONTE_EXTERNA, sem nova tentativa nem consulta à OpenAlex para essa semente

### Requirement: Item fora do arquivo de sementes retirado da coleção
O comando SHALL retirar da coleção de sementes todo item de topo cujo DOI não está no arquivo
de sementes, inclusive o item sem DOI. A retirada MUST NOT apagar o item da biblioteca nem
tirá-lo de outra coleção. O plano SHALL nomear cada item pela chave, pelo DOI, se houver, e
pelo título.

#### Scenario: Semente retirada do arquivo
- **WHEN** a tabela da semente de DOI `10.5753/wetie.2023.236130` sai do arquivo de sementes e se executa `sementes sincronizar --gravar`
- **THEN** o item sai da coleção de sementes e continua na biblioteca do grupo

#### Scenario: Item sem DOI na coleção
- **WHEN** a coleção tem um item de topo sem DOI
- **THEN** o plano o lista para retirar, pela chave e pelo título

### Requirement: Gravação da sincronização
Com `--gravar` e algo a alinhar, o comando SHALL guardar a cópia corrente em `[temporarios] restauracao` antes do primeiro pedido de escrita e gravar item a item, com o controle de
versão do item. Conflito de versão, limite de uso, pedido de espera ou outra recusa MUST
interromper sem nova tentativa, nomeando o item e os já gravados.

#### Scenario: Conflito na retirada
- **WHEN** o item a retirar mudou no Zotero depois da leitura da coleção
- **THEN** a gravação para nesse item com FONTE_EXTERNA, os anteriores ficam gravados e nenhuma etapa encadeada roda

#### Scenario: Nada a alinhar
- **WHEN** se executa `sementes sincronizar --gravar` com a coleção já alinhada
- **THEN** nenhum ponto de restauração é criado, e o comando segue para as etapas encadeadas

### Requirement: Complemento encadeado à sincronização
Com `--gravar`, depois do alinhamento, o comando SHALL executar, em ordem e com o mesmo
arquivo de sementes, as etapas de cópia da coleção, de metadados pela OpenAlex, de complemento
do resumo pelo Crossref e de complemento do Zotero. A falha de uma etapa MUST interromper as
seguintes, com o código dela e o nome da etapa. Semente ainda pendente MUST parar o comando
com DADOS depois da cópia.

#### Scenario: Sincronização completa
- **WHEN** se executa `sementes sincronizar --gravar` e toda semente termina com item na coleção
- **THEN** a cópia é regravada, o cache de metadados recebe as respostas que faltavam e o resumo e as etiquetas são completados no Zotero

#### Scenario: Pendência de item
- **WHEN** uma semente fica sem item depois do alinhamento
- **THEN** a cópia é regravada, o comando sai com DADOS, nomeando a semente e o motivo, e a etapa de metadados não roda

#### Scenario: Falha na OpenAlex
- **WHEN** a etapa de metadados recebe erro da OpenAlex
- **THEN** o comando sai com FONTE_EXTERNA, nomeando a etapa, e a etapa de complemento do Zotero não roda

#### Scenario: Ensaio sem encadeamento
- **WHEN** se executa `sementes sincronizar` sem `--gravar`
- **THEN** nenhuma etapa encadeada roda

### Requirement: Composição da geral e da restrição no ensaio
`termos ensaiar` SHALL relatar, para a geral e para a restrição às complementares (a união das
expressões complementares), cada uma com a composição de facetas declarada no protocolo, quantas
sementes a satisfazem só pelo título e quantas pelos três campos juntos, com a lista das que não
a satisfazem. O relato SHALL dizer que é dry run sobre a cópia do Zotero, que as palavras-chave
vêm da OpenAlex, e não da base, e que a composição ignora a proximidade e os campos que cada
base indexa.

#### Scenario: Contagem da geral e da restrição
- **WHEN** o ensaio termina
- **THEN** a saída traz as duas contagens da geral e as duas da restrição, cada uma com o
  total de sementes, e a ressalva sobre a origem das palavras-chave

#### Scenario: Composições lidas do protocolo
- **WHEN** o protocolo declara uma geral e duas complementares
- **THEN** o ensaio imprime a composição da geral ao lado da união das complementares, lidas do
  protocolo, e não fixadas no código

#### Scenario: Semente que a restrição perderia
- **WHEN** uma semente satisfaz a composição da geral e não a de nenhuma complementar
- **THEN** o ensaio a lista entre as que a restrição não alcança, e a lista indica as facetas
  não âncora sem termo na semente

### Requirement: Exclusão no ensaio
Quando o protocolo declara termo em `[excluidos]`, `termos ensaiar` SHALL procurar os termos da
STR de exclusão, com as formas de plural que ela traz, no título, nas palavras-chave e no resumo
de cada semente, e imprimir cada termo encontrado com o campo. Nas composições da geral e da restrição às complementares, a semente com termo excluído
SHALL deixar de satisfazer a composição: na conta só pelo título, quando o termo excluído está no
título; na conta pelos três campos, quando está em qualquer deles. O relato SHALL trazer, ao lado
de cada contagem com a exclusão, a mesma contagem sem ela, e SHALL listar as sementes que a
exclusão retira, com o termo e o campo.

#### Scenario: Termo excluído no resumo
- **WHEN** o resumo de uma semente que satisfaz a composição da geral pelos três campos traz
  `bloom's taxonomy`, termo da STR de exclusão, e o título não o traz
- **THEN** o ensaio imprime o termo com a marca do resumo; a semente não entra na contagem da
  geral pelos três campos com a exclusão, entra na contagem sem ela, e é listada entre as que a
  exclusão retira, com o termo e o campo

#### Scenario: Termo excluído fora do título não afeta a conta só pelo título
- **WHEN** a semente satisfaz a composição só pelo título e o termo excluído aparece só nas
  palavras-chave
- **THEN** ela continua na contagem só pelo título com a exclusão

#### Scenario: Restrição não confunde exclusão com perda da restrição
- **WHEN** a semente satisfaz a composição da geral e a de uma complementar, e traz termo
  excluído
- **THEN** ela é listada entre as que a exclusão retira e não entre as que a restrição perderia

#### Scenario: Sem termo excluído
- **WHEN** `[excluidos]` não traz termo
- **THEN** a saída do ensaio não traz linha sobre a exclusão e as contagens são as de hoje

#### Scenario: Cobertura lexical sem exclusão
- **WHEN** a semente traz termo excluído e termo de cada faceta âncora
- **THEN** a cobertura lexical pelas facetas âncora a conta
