# RSL-01 — Representação do conhecimento sobre práticas educacionais e seus fatores situacionais

Revisão sistemática de literatura sobre modelos conceituais, ontologias e outros sistemas de
organização do conhecimento que representam formalmente práticas do processo de
ensino-aprendizagem e/ou os fatores situacionais que condicionam a sua aplicação.

Conduzida pelo **RS Banyan**, com o **PRISMA** como diretriz de apresentação.

Este arquivo é a **porta de entrada** do repositório: como executar, onde fica cada coisa e
quem a escreve. **O que se faz, em que ordem e com que apoio** — módulos, etapas, passos,
comandos com os parâmetros e índices da busca — está no
guia de procedimentos (`[guia] fluxo`). Nenhum dos dois repete o conteúdo dos
documentos que indexam.

## Como executar

Toda operação passa por um ponto de entrada único, a partir da raiz do projeto, com
**Python 3.12+** e só a biblioteca padrão:

```bash
PYTHONPATH=src python3 -m rsl <subcomando>     # ou, de dentro de src/: python3 -m rsl …
python3 -m rsl                                 # sem subcomando: a ajuda, com os códigos
python3 -m rsl <subcomando> -h                 # parâmetros de cada subcomando
```

Nos documentos, os comandos aparecem como `python3 -m rsl …`, com `src/` no caminho de
importação. A configuração é `config.toml`, na raiz; a variável de ambiente `RSL_CONFIG`
aponta outro arquivo, para ensaio e autoteste. O que cada chave significa está nos
comentários do próprio `config.toml`; a forma que o leitor exige do protocolo, dos procedimentos de busca e
do arquivo de sementes, do guia de procedimentos, em `python3 -m rsl projeto mostrar --gramatica`; o
valor em uso de cada parâmetro e a
sua origem, em `python3 -m rsl projeto mostrar --configuracao`. O que cada subcomando faz e aceita está na sua ajuda (`-h`) e,
como contrato, em `openspec/specs/`; a ordem de uso, no guia de procedimentos (`[guia] fluxo`).

A bateria de provas é `python3 -m rsl projeto validar --autoteste`: por padrão ela traz uma linha por grupo, com o
resultado, as falhas sob o grupo e a conclusão; `--verbose` lista as falhas, os casos não executados
e o resumo por grupo, com a contagem; `--detalhado` implica `--verbose` e lista também cada caso aprovado,
`--grupo CHAVE` roda só uma área de desenvolvimento e, sem falha, termina PARCIAL, e `--tempo`
relata o custo de cada grupo e o total. Cada grupo roda num processo próprio, até um por
núcleo ao mesmo tempo, e o relato sai na ordem dos grupos.

### Zotero

As sementes ficam na coleção de `[zotero] seeds_library`/`seeds_collection`; os registros
das buscas, na de `search_library`/`search_collection` (uma subcoleção por base, uma
coleção por execução, `duplicatas` para as repetições). As quatro chaves são obrigatórias,
na forma `groups/<id>` ou `users/<id>` e chave de coleção do Zotero. A via de acesso é a de
`[zotero] acesso`: `local` (o Zotero aberto na máquina, com o acesso local habilitado) ou
`web` (API web, com chave); nenhum subcomando troca de via sozinho, e convém manter a
mesma via na sessão. O comportamento de cada subcomando está na spec `acesso-ao-zotero` e
na ajuda.

A chave da API web só se exige na via `web`. Ela é emitida pelo pesquisador, com escrita só
na biblioteca de grupo, e fica fora do controle de versão: na variável de ambiente
`ZOTERO_API_KEY` ou, na falta dela, na linha `ZOTERO_API_KEY=<chave>` do `.env` da raiz. O
`.env` tem de estar no `.gitignore`; se não estiver, a leitura é recusada com CONFIGURACAO. A
chave nunca se grava em arquivo versionado nem se imprime, e em relato aparecem só os quatro
últimos caracteres. Por padrão, os subcomandos leem a coleção de sementes viva do Zotero; na via
`web`, isso exige a chave, e sem ela o comando sai com CONFIGURACAO. Com `--copia`, o comando
lê o instantâneo de `[temporarios] zotero`, sem rede e sem chave. Antes de
`sementes sincronizar` pela via `web`, sincronizar o cliente do Zotero
com o servidor: a API web não vê edição que o cliente ainda não enviou ao servidor.

Na via `local`, a leitura dispensa chave, mas a escrita exige duas credenciais da API local:
a chave da API local (`ZOTERO_LOCAL_API_KEY`) e o identificador do servidor
(`ZOTERO_SERVER_ID`). Elas ficam onde fica a chave web (variável de ambiente ou linha do
`.env` listado no `.gitignore`), com as mesmas guardas, e só se leem no primeiro pedido de
escrita. Sem elas, a escrita sai com CONFIGURACAO antes de qualquer pedido. O pesquisador as
obtém no Zotero da máquina, aberto e com o acesso local habilitado:

```bash
# 1. Identificador do servidor: ler o cabeçalho Zotero-Server-ID da resposta.
curl -i http://localhost:23119/api/

# 2. Chave da API local: ler o parâmetro `key` do JSON da resposta.
curl -d '{ "appName": "<nome da aplicação>" }' -H "Content-Type: application/json" \
     -H "Zotero-Server-ID: <Zotero-Server-ID>" -X POST http://localhost:23119/api/local/authorize
```

Os dois valores vão para o `.env` (`ZOTERO_SERVER_ID=…` e `ZOTERO_LOCAL_API_KEY=…`), nunca
para arquivo versionado nem para a conversa com o agente.

### Leitura viva, `--copia`, `--rebaixar` e complemento

O Zotero é a fonte única dos dados dos estudos. As sementes e os registros das execuções
saem das coleções dele; o instantâneo das sementes em `[temporarios]` é cache de leitura, não se
edita e não substitui a coleção viva. Por padrão, os subcomandos leem a coleção de sementes
viva e, se ela não responder, saem com FONTE_EXTERNA, sem cair no instantâneo. Com `--copia`,
leem o instantâneo de `[temporarios] zotero`, sem rede; sem ele, saem com DADOS. O instantâneo é
produzido só por `sementes sincronizar --gravar`, que lê a coleção viva e, depois, as etapas
seguintes leem o arquivo recém-gravado. As palavras-chave do estudo ficam nas etiquetas do item:
as automáticas, criadas na importação, e as de trabalho, criadas pelo pesquisador, convivem no
mesmo campo; o item com qualquer etiqueta conta como tendo palavras-chave, e o complemento não
acrescenta as da OpenAlex.

Com `[temporarios] usar_cache = true`, todo subcomando que lê sementes ou exportações de
execução parte dos caches de `[temporarios]`, como se `--copia` fosse dado; para as cópias de
execução, a conferência com o Zotero segue valendo. Toda leitura de exportação de execução
passa por um só ponto, em qualquer subcomando, e o primeiro passo dele é perguntar ao Zotero,
pelo marcador da cópia, se a coleção tem versão mais atual. Com o Zotero respondendo, cada
cópia é conferida pela versão da biblioteca: a igual é usada, a obsoleta ou ausente é baixada
de novo antes do cálculo — o instantâneo pela etapa de cópia de `sementes sincronizar`, a de
execução por `buscas obter` — e nunca se calcula sobre cópia que a conferência apontou
divergente. Sem resposta do Zotero, com qualquer valor de `usar_cache`, a cópia presente é
usada e relatada não verificada, com a data da última verificação, e a ausente vira defasagem
da leitura que a precisava, nomeando o comando que a obtém; o subcomando não sai com DADOS nem
com FONTE_EXTERNA por isso e não faz novo pedido ao Zotero por outra cópia. Com `--copia`, em
qualquer modo, nenhuma cópia de execução é conferida nem baixada: a presente é lida como está
e relatada não verificada, e a ausente é defasagem, sem acesso à rede.

Antes de ler uma cópia de execução, o ponto único da leitura a confere com a coleção viva, em
dois níveis: a versão da biblioteca (`If-Modified-Since-Version`) e o mapa de
versões da coleção. Só o que mudou é baixado, e o marcador `<arquivo>.versao.json` guarda
biblioteca, coleção, via, versão de cada item e a data da leitura e da verificação; uma mudança
em outra coleção reaproveita a cópia sem baixar. Os subcomandos de análise que usam cópias de
execução aceitam `--rebaixar`, que as baixa de novo mesmo com elas atualizadas; `--rebaixar` não
baixa nem regrava o instantâneo das sementes. A conferência regrava no marcador
`verificada_em` (a data em que a cópia foi reaproveitada) ou `nao_verificada` (a última leitura
sem resposta do Zotero); `projeto mostrar` e `--falhas` listam as cópias não verificadas, com a
data da última verificação e o comando que as renova, sem acessar o Zotero. `buscas importar`
grava a cópia baixada da coleção com marcador, em vez da exportação da base, e `buscas obter`
recompõe o cache pela mesma via — o comando que a defasagem de exportação ausente nomeia, com
a base, a expressão e a execução.

`corpus complementar` preenche no item do Zotero os campos vazios de resumo, palavras-chave e
idioma (lista de `[metadados] campos` ou de `--campos`), com fonte externa só para o campo
vazio: OpenAlex para os três, e Crossref para o resumo que continuar vazio. Cada campo
gravado deixa no `Extra` a linha `rsl-complemento: <campo> <fonte> <AAAA-MM-DD>`. O alvo é
uma base (opcionalmente por expressão e execução), uma coleção ou um item; sem `--gravar`, o
comando só lê o Zotero e o cache e imprime o plano, sem consultar fonte externa nem gravar.

As respostas da OpenAlex e do Crossref ficam em `[temporarios] metadados` no formato bruto, com
a data e hora da consulta no arquivo `<nome>.consulta` ao lado da resposta. Elas são lidas do
cache antes de qualquer consulta, com `usar_cache` verdadeira ou falsa, e não são tidas como
obsoletas: renovar é apagar a resposta e consultar de novo por `sementes sincronizar --gravar`
ou `corpus complementar --gravar`. A resposta gravada antes da data continua aceita, com a data
desconhecida. A leitura e a gravação dos três caches — o instantâneo das sementes, as cópias de
execução e as respostas de metadados — passam por `src/rsl/cache.py`, o ponto único que resolve
o caminho de `[temporarios]` e o modo; nenhum outro módulo monta esses caminhos.

### Versão ativa, `obsoletas` e expurgo

Cada par (base, expressão) tem uma só **versão ativa**: a execução de maior `data_hora`,
empates incluídos; as anteriores ficam vencidas. O `estado` é obrigatório em cada execução e
vale `ativa`, `vencido` ou `expurgada`; a execução `expurgada` não disputa, a de retorno zero
concorre como as demais, e a leitura confere o `estado` gravado com o cálculo. Status inválido
no grupo mais recente deixa o par **sem versão ativa**: nenhuma execução anterior é reativada
e as leituras reprovam até a correção do status.

`buscas versionar [--base B] [--expressao E] [--gravar]` mostra o plano por par e as divergências
entre o `estado` gravado e o calculado. Com `--gravar`, materializa o estado, recusa o par sem
versão ativa (REPROVADO, nada gravado) e move a coleção vencida para a subcoleção `obsoletas`
da coleção das buscas, criada quando falta; a coleção da ativa encontrada em `obsoletas` volta
à subcoleção da base. `buscas importar` grava `estado` `ativa` e aplica a mesma
movimentação.

A migração do registro anterior a esta regra é `buscas versionar` (plano), conferência do
plano pelo pesquisador e `buscas versionar --gravar`; a leitura de `nao executado` vale
`vencido`. `buscas expurgar [--base B] [--expressao E] [--gravar]` apaga itens e coleções das
versões vencidas: o item só sai quando todas as suas coleções estão no expurgo, e não está em
`duplicatas` de execução preservada nem na coleção de sementes. Os itens vão em lotes de até
50, antes das coleções, com a versão da biblioteca conferida a cada lote; a execução passa a
`expurgada` e o item apagado fica na lixeira do Zotero, não esvaziada.

### Termos de uso e limites das fontes externas

Conferidos em **2026-12-04** nas páginas oficiais. O projeto não envia e-mail nem outra
identificação pessoal, faz uma consulta por vez e para no primeiro erro, sem nova tentativa
(AGENTS.md §9), salvo a exceção do erro de rede transitório no TemaTres, descrita abaixo.

| Fonte | Termo e limite vigente | Fonte da informação |
| --- | --- | --- |
| OpenAlex | Uso casual sem chave; a chave gratuita eleva o orçamento diário e é exigida para paginar além da primeira página. Limite por segundo: **10 sem chave**, 30 com chave gratuita; orçamento diário de US$ 1 na conta gratuita. Excesso responde 429 com `Retry-After`. Dados em CC0. | <https://docs.openalex.org/how-to-use-the-api/rate-limits-and-authentication> |
| Crossref | Acesso sem cadastro. Pool público: consulta de DOI **5 req/s**, concorrência 1; filtros e consultas 1 req/s, concorrência 1. O pool *polite* (10 req/s, concorrência 3) exige `mailto` ou `agent` com e-mail, que o projeto não envia. Excesso responde 429; bloqueio manual responde 403. | <https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication/> |
| API web do Zotero | Sem limite numérico publicado; pode enviar `Backoff` e responde 429 com `Retry-After`; no máximo cerca de 4 requisições concorrentes. A API local não aplica limite. Os termos proíbem sobrecarregar o serviço e acessá-lo por rastreamento fora da API. | <https://www.zotero.org/support/dev/web_api/v3/basics> e <https://www.zotero.org/support/terms/terms_of_service> |

Como a consulta é uma por DOI, com pausa de 1 s (`metadados.PAUSA`), ela fica dentro dos
limites acima. A consulta aos instrumentos TemaTres também é uma por vez, com a pausa de
`[termos] pausa` do `config.toml` (padrão 1,0 s); aumentá-la reduz a taxa de requisições ao
serviço público de terceiro. Aumentar a cadência ou paralelizar exige conferir de novo estes
limites.

No TemaTres, e só nele, o erro de rede transitório — conexão reiniciada ou interrompida pelo
servidor, leitura incompleta, EOF do TLS ou tempo esgotado — tem até `[termos]
novas_tentativas` novas tentativas da mesma requisição (teto 2, do AGENTS.md §9), com espera
de `[termos] espera_nova_tentativa` segundos (padrão 5,0 s) dobrando a cada uma, com até 50 %
sorteados a mais; cada uma é avisada na saída. HTTP 403, 429, 5xx, captcha, DNS, conexão
recusada e certificado continuam interrompendo na hora. Esgotadas as novas tentativas, a
interrupção e o manifesto da consulta manual seguem como antes.

### Primeira leitura do estado

Para saber onde o projeto está, o que existe, o que falta, o que está defasado e o que foi
medido, a primeira leitura é **um comando só**, somente leitura, que não grava arquivo, não
acessa rede e não exige outra conferência antes:

```bash
python3 -m rsl projeto mostrar
python3 -m rsl projeto mostrar --mapa      # encadeamento fonte → saída, com o estado
python3 -m rsl projeto mostrar --etapas    # módulos e etapas com a evidência
python3 -m rsl projeto mostrar --fluxo     # identificados, duplicatas e únicos por base
python3 -m rsl projeto avaliar              # dossiê de consistência pela rubrica
python3 -m rsl projeto avaliar --detalhado --secao busca
```

Artefato ausente vira `ausente`/`não medido`, não erro fatal; só `config.toml` inválido e
protocolo ilegível interrompem. O panorama mostra o **estado**; o dossiê mede a
**consistência verificável** pela rubrica e não é nota de qualidade científica. O grafo e a
rubrica são dados do projeto, em `[gestao] avaliacao`, editados
pelo pesquisador; nenhum subcomando grava esse arquivo.

### Saída, fecho e códigos de saída

A forma textual de todo subcomando termina, nesta ordem, com o bloco `RESUMO` (o desfecho e
as contagens que o sustentam, em até cinco linhas) e, quando o código é diferente de OK, com
o bloco `AÇÕES CORRETIVAS` (com o que corrigir e o comando quando existe, sem repetição e
sem corte de texto) e a linha que nomeia o código; nada sai depois dessa linha. A saída OK
não traz `AÇÕES CORRETIVAS` nem linha de código. Com `--json`, o fecho textual vai para o
stderr, o stdout fica só com o objeto legível por máquina, o documento traz o campo `resumo`
com as linhas do bloco `RESUMO` e não traz `acoes`; as ações corretivas são só da forma
textual (no fecho do stderr).

A largura máxima da linha é `[apresentacao] largura` do `config.toml` (padrão 80, inteiro de
40 a 200), inclusive na ajuda; a linha mais longa é quebrada entre palavras, com recuo na
continuação e sem cortar texto, salvo a palavra indivisível como um caminho. O documento
`--json` e os arquivos gravados não são quebrados. A saída é enxuta por padrão: traz os
problemas, os achados que pedem ação, as mensagens de erro e o fecho. Todo subcomando aceita
`--verbose`, que acrescenta medidas, itens aprovados ou sem mudança listados um a um,
tabelas de conferência e caminhos de fonte, sem retirar nada da saída enxuta nem alterar o
código de saída, o `RESUMO`, as ações, os arquivos gravados ou o documento `--json`. No
autoteste e em `projeto avaliar`, `--detalhado` implica `--verbose`.

Todo subcomando termina com um destes códigos:

| Código | Nome | Quando |
| --- | --- | --- |
| 0 | OK | a operação terminou e nada reprovou |
| 1 | REPROVADO | uma conferência ou condição de aceite reprovou o conteúdo |
| 2 | USO | argumento ou subcomando inválido |
| 3 | CONFIGURACAO | `config.toml` ausente, inválido ou incompleto, ou protocolo inexistente |
| 4 | PROTOCOLO_ILEGIVEL | protocolo, fonte de procedimento de busca, arquivo de sementes, de exceções de flexão, resultado de sondagem ou arquivo de avaliação fora da gramática que o leitor exige |
| 5 | DADOS | arquivo alimentado, exportação ou arquivo de entrada ausente ou ilegível |
| 6 | PARCIAL | autoteste sem falha, com casos não executados; validação agregada sem reprovação, com conferência pulada |
| 7 | FONTE_EXTERNA | fonte externa com erro, bloqueio, captcha ou limite excedido |

Quando mais de uma condição ocorre, vale a mais grave: CONFIGURACAO, PROTOCOLO_ILEGIVEL,
DADOS, FONTE_EXTERNA, REPROVADO, PARCIAL.

## Mapa

O caminho de cada artefato se escreve só no `config.toml`; aqui, como em todo documento, cita-se a
chave (`projeto mostrar --configuracao` imprime o caminho de cada uma). Os artefatos se organizam em cinco
entidades versionadas, cada uma com a sua pasta fechada (`pasta`), e numa pasta de temporários
fora do controle de versão. Artefato marcado *sob demanda* é criado quando o primeiro arquivo
chega. A chave de documento que aponta arquivo ausente reprova: os arquivos do protocolo de busca já na
leitura da configuração (CONFIGURACAO), os demais em `projeto validar --configuracao`.

A configuração reprova a chave fora da pasta da sua entidade, a pasta versionada dentro dos
temporários, listada no `.gitignore` ou sobreposta a outra, e o cache ou a saída fora dos
temporários. `projeto validar --configuracao` reprova arquivo ou pasta, dentro da pasta de uma entidade, que não
seja o de uma chave dela; `projeto validar --configuracao` reprova o caminho escrito fora do `config.toml`,
inclusive com marcador (`<base>`, `{base}`, `*`).

**Protocolo** (`[protocolo] pasta`): o que se decide antes de executar.

| Chave | O que contém | Quem escreve |
| --- | --- | --- |
| `[protocolo] questoes` | questão de revisão geral e específicas (com o parágrafo PCC) e facetas | pesquisador |
| `[protocolo] controle_terminologico` | quadro terminológico por faceta e idioma (linhas `livre`, `descritores`, `relacionados`) e instrumentos de controle terminológico; a consulta e a decisão sobre cada termo ficam em `[protocolo] termos` | pesquisador; `termos validar --gravar` e `termos padronizar --gravar` |
| `[protocolo] expressoes` | strings de busca por faceta, expressões, notas operacionais e parâmetros de qualidade da busca; fonte única dos parâmetros que declara; a STR traz o plural por regra, serve à validação visual e ao ensaio, pode ir a consulta sem expectativa de sucesso, e nenhuma base parte dela (parte do quadro) | pesquisador; `expressoes gerar --gravar`, a partir do quadro terminológico |
| `[protocolo] criterios` | critérios de elegibilidade | pesquisador |
| `[protocolo] revocacao` | objetivos da pesquisa, nível de revocação e escada de ajuste | pesquisador |
| `[protocolo] fontes` | bases de dados (ordem e via de acesso), acervos especiais e pessoais e regras do conjunto-semente | pesquisador |
| `[protocolo] procedimentos` | procedimentos P1..Pn (a alocação de pessoas fica no plano, não aqui) | pesquisador |
| `[protocolo] instrumentos` | instrumentos, ferramentas e extração dos dados | pesquisador |
| `[protocolo] analise` | protocolo de análise: parâmetros de análise dos artefatos (cobertura conceitual, granularidade, formalização, avaliação, limitações), síntese dos resultados, busca retrospectiva e rastreabilidade; fonte da análise de conteúdo (M4/E1); TOML, esquema em `projeto mostrar --gramatica` | pesquisador; a skill `analisar-conteudo-dos-estudos` aplica |
| `[protocolo] geral` | informações gerais: tópicos preliminares, delimitação do assunto e objeto; TOML, esquema em `projeto mostrar --gramatica` | pesquisador |
| `[protocolo] sementes` | conjunto-semente, uma tabela `[[sementes]]` por estudo, com o controle e o juízo do pesquisador; os dados de cada semente ficam no Zotero, ligados pelo DOI | pesquisador; nenhum subcomando grava |
| `[protocolo] glossario` | glossário das métricas da busca: pergunta, conjunto, numerador, denominador, cálculo, parâmetro e consequência de cada uma, e os procedimentos que as alimentam; sem valor medido nem valor de limiar | pesquisador e agente, a pedido; nenhum subcomando lê nem grava |
| `[protocolo] termos` | arquivo de termos: uma tabela `[[termos]]` por termo do quadro, com a consulta aos tesauros (campos do script: `consultado_em`, `origem_da_consulta`, `termos_localizados`, `termo_recomendado`, `classificacao_recomendada`, sempre gravado no termo consultado: `descritor`, `sinônimo`, `sugestão` ou `sem sugestões`) e a decisão do pesquisador (`recusa_padronizacao`, `termo_adotado`, `aceite_ReT`, `equivale`, `nota_escopo`) a contagem de número (`contagem`, `formas`, `origem`) e a escolha por base (`reducao = { base = "motivo" }`, `subconjuntos = { base = ["id"] }`); e tabelas `[[palavras]]` com a contagem da palavra principal de uma locução (em `en`, a última palavra; em `pt` e `es`, a primeira) | pesquisador e agente, a pedido; no termo interrompido por fonte externa, o pesquisador preenche a consulta com `origem_da_consulta = "manual"`; `termos validar --gravar`, `termos padronizar --gravar` e `termos buscar --gravar` gravam os campos do script; `termos validar --gravar` só acrescenta a tabela do termo novo, retira a do termo que saiu do quadro, regrava as linhas da consulta, insere `termo_adotado = ""` em todo termo consultado e põe `aceite_ReT = ""` no termo consultado que aguarda aceite, sem reescrever o resto |

A contagem de número se decide no termo, na palavra principal ou pela regra do idioma, nessa
precedência; o ensaio de `buscas gerar` mostra a origem de cada forma. Contagem por termo igual à
da sua palavra é redundante, e várias locuções com a mesma palavra e a mesma contagem são
palavra candidata: as duas se relatam em `protocolo validar --termos`, sem reprovar. `aceite_ReT` do
termo consultado sem sugestões vale como aceito e não se grava; o do termo consultado que aguarda
a decisão se grava vazio (`""`), à vista do pesquisador. A reconsulta de um termo apaga os campos da consulta e preserva a decisão.

**Guia** (`[guia] pasta`): o guia de procedimentos, na raiz.

| Chave | O que contém | Quem escreve |
| --- | --- | --- |
| `[guia] fluxo` | módulos, etapas e passos, com fonte, script, skill e apoio | pesquisador e agente, a pedido |
| `[guia] conferencias` | as conferências transversais, que valem em qualquer etapa; as citações de comando da tabela entram no catálogo | pesquisador e agente, a pedido |
| `[guia] indices` | os índices da localização dos estudos: o que mede, o limiar e a origem de cada um | pesquisador e agente, a pedido |
| `[guia] apoio` | o catálogo de apoio: passo → skill e comando, e as regras da conferência | pesquisador e agente, a pedido |
| `[guia] catalogo` | o catálogo do guia, gerado: contagem de passos e índices por skill e por comando | `projeto gerar --catalogo --gravar`; não se edita à mão |

**Relato** (`[relato] pasta`): as saídas finais da revisão, geradas, versionadas e não editadas à mão.
`[relato] protocolo` é o protocolo consolidado legível — informações gerais, protocolo de busca e
análise —, montado por `protocolo gerar --gravar` a partir dos arquivos de `[protocolo]` e do modelo
de `[gestao] modelo_protocolo`; `protocolo validar` reprova o gerado defasado. Corrigem-se o TOML e
o modelo e regenera-se, nunca o gerado.
`[relato] plano` é o plano consolidado legível — as oito seções de `[gestao.plano]`, na ordem
do modelo —, montado por `projeto gerar --plano --gravar` a partir dos arquivos de `[gestao.plano]`
e do modelo de `[gestao] modelo_plano`; `projeto gerar --plano` reprova o gerado defasado.
Corrigem-se as fontes ou o modelo e regenera-se, nunca o gerado.
`[relato] avaliacao` é o retrato datado do dossiê, em Markdown, gravado de forma atômica por
`projeto avaliar --gravar` com o conteúdo de `--detalhado` e a data e a hora da avaliação; não se
edita nem se confere contra o estado — descreve o projeto na data que declara.

**Gestão** (`[gestao] pasta`): o plano e o acompanhamento da revisão.

| Chave | O que contém | Quem escreve |
| --- | --- | --- |
| `[gestao.plano]` (`introducao`, `escopo`, `cronograma`, `recursos`, `custos`, `qualidade`, `riscos`, `uso_ia`) | plano, um arquivo por seção de primeiro nível: contexto, objetivos e base metodológica na introdução, e as demais seções com os títulos e a numeração do modelo | pesquisador |
| `[gestao] avaliacao` | rubrica e grafo do projeto; o componente de artefato cita a `chave`; esquema em `projeto mostrar --gramatica` | pesquisador; nenhum subcomando grava |
| `[gestao] modelo_protocolo` | modelo do protocolo consolidado legível: texto fixo e um marcador por seção, na ordem do documento gerado; forma em `projeto mostrar --gramatica` | pesquisador |
| `[gestao] modelo_plano` | modelo do plano consolidado legível: texto fixo e um marcador por chave de `[gestao.plano]`, na ordem do documento gerado; forma em `projeto mostrar --gramatica` | pesquisador |

**Execução** (`[execucao] pasta`): o que se registra ao executar e o juízo sobre os resultados.

| Chave | O que contém | Quem escreve |
| --- | --- | --- |
| `[execucao] buscas` | pasta de cada base (o padrão traz `{sigla}`), fechada, com quatro arquivos de nome fixo e, depois da primeira execução importada, `execucoes.toml`; esquema em `projeto mostrar --gramatica` | ver os arquivos abaixo; base nova começa por `buscas iniciar`, que cria os três editáveis |
| `adaptador.toml`, na pasta da base | o que a base faz: sintaxe, regras de montagem, capacidades do adaptador; situação e estado são calculados, não se escrevem | pesquisador e agente, a pedido |
| `sondagens.toml`, na pasta da base | roteiros das sondagens (`[[sondagens]]`) e, no bloco delimitado do fim, os resultados registrados, com selo | roteiro: pesquisador e agente, a pedido; bloco de resultados: só `buscas sondar` |
| `estrategia.toml`, na pasta da base | o que se decide fazer na base: critérios, cobertura (`plural`, `teto`, classes de derivação), consultas, execução, variantes previstas (`[[variantes]]`, por classe e degrau da escada do protocolo) e ressalvas; `[[radical]]` e `[[subconjuntos]]` declaram só a estrutura (id, faceta, campo, rótulo); os termos de cada um e a redução da base moram na tabela do termo, em `[protocolo] termos` (`reducao`, `subconjuntos`), e a forma radical se deriva da STR | pesquisador e agente, a pedido; `buscas gerar --gravar` regrava o procedimento, não a estratégia |
| `procedimento.md`, na pasta da base | procedimento de busca da base, em sete seções; saída de geração, não se edita à mão | `buscas gerar --gravar` |
| `execucoes.toml`, na pasta da base — *sob demanda* | execuções da base, em TOML (`[[execucoes]]`, com a consulta em string literal, sem escape): por execução, identificador, expressão, texto completo, filtros, data e hora, retorno, registros lidos, coleção do Zotero e `estado` (`ativa`, `vencido` ou `expurgada`); ausente enquanto a base não tem execução | `buscas importar`, `buscas versionar --gravar`, `buscas expurgar --gravar` e `corpus deduplicar --gravar` |
| `[execucao] sensibilidade` — *sob demanda* | amostra da perda da restrição a classificar, uma por base (`[[amostra]]`, com `doi`, `ano`, `titulo`, `palavras_chave` e o nome do arquivo da visão de leitura em `resumo`, calculados; `facetas` com a lista dos termos reconhecidos no casamento local, uma faceta por linha; `elegivel` — vazio, `yes` ou `no` — e `nota` do pesquisador); a regravação preserva o que já está preenchido | `indicadores medir --sensibilidade`; pesquisador classifica |
| `[execucao] mapeamento_zotero` — *sob demanda* | etapas posteriores à identificação, no Zotero (TOML): por etapa entre `triagem_titulo_resumo`, `texto_completo` e `incluidos`, uma coleção ou uma etiqueta; o arquivo pode faltar, e sem etapa mapeada `corpus contar` relata só a identificação | pesquisador |
| `[execucao] instantaneo_prisma` — *sob demanda* | instantâneo das chaves por etapa (TOML): a origem e as chaves ordenadas de cada etapa mapeada, com a data e hora; permite repetir as contagens sem o Zotero e não guarda contagem | `corpus contar --gravar` |

**Temporários** (`[temporarios] pasta`), fora do controle de versão: o que se obtém do Zotero e
das fontes externas e o que se regenera. Num clone, ausentes.

| Chave | Natureza | O que contém | Quem escreve |
| --- | --- | --- | --- |
| `[temporarios] pasta` | saída e cache | também o manifesto da consulta manual dos termos (`consulta_manual_termos_<AAAAMMDD-HHMMSS>.md`: a requisição interrompida e as restantes, com termo, faceta, idioma, instrumento, tarefa e URL; passivo) e as exportações usadas nas sondagens (`sondagens/<sigla>/`, identificadas pelo SHA-256 no resultado registrado) | `termos buscar --gravar`, só na falha de fonte externa; pesquisador, ao exportar |
| `[temporarios] execucoes` | cache | cópia de cada execução baixada da coleção do Zotero, por base e identificador, com o marcador `.versao.json` ao lado; conferida em dois níveis pelo ponto único da leitura e recomposta por `buscas obter`; sem resposta do Zotero, em qualquer modo, a cópia presente é usada e marcada não verificada, e a ausente é defasagem da leitura que a precisava | `buscas importar`; `buscas obter`; o ponto único da leitura |
| `[temporarios] zotero` | cache | instantâneo da coleção de sementes, lido com `--copia` sem conferência e, no modo cache, conferido e renovado pela versão da biblioteca, com marcador `.versao.json` ao lado | `sementes sincronizar --gravar` |
| `[temporarios] metadados` | cache | respostas brutas da OpenAlex e do Crossref por semente, nomeadas pelo DOI, com a data e hora da consulta em `<nome>.consulta` ao lado | `sementes sincronizar`; `corpus complementar` |
| `[temporarios] restauracao` | cache | pontos de restauração do alvo, gravados antes da primeira escrita de `sementes sincronizar --gravar` e de `corpus complementar --gravar` | os mesmos |
| `[saidas] registros` | saída | registros com pertinência e marcas, inclusive a marca `duplicata_de` da primeira passagem | `corpus derivar` |
| `[saidas] contagens` | saída | contagens por base e expressão | `expressoes contar` |
| `[saidas] ordem_filtragem` | saída | ordem da 1ª filtragem | `corpus filtrar` |
| `[saidas] fidelidade` | saída | divergências entre derivação e execução direta, por base e expressão | `indicadores medir --fidelidade` |
| `[saidas] indicadores` | saída | relatório dos indicadores de qualidade da busca, por base e na união | `indicadores gerar` |
| `[saidas] candidatos` | saída | termos candidatos da amostra classificada, com elegíveis, não elegíveis e acréscimo | `indicadores diagnosticar --sensibilidade` |
| `[saidas] leitura_sensibilidade` | saída | visão de leitura da amostra: título, ano, DOI, palavras-chave, resumo e semelhança com as sementes, na ordem de leitura; o resumo não vai ao arquivo versionado | `indicadores medir --sensibilidade` |
| `[saidas] perda` | saída | todos os registros da perda, com chave, ano, título e DOI, na ordem do título | `indicadores medir --sensibilidade` |
| `[saidas] folha_sondagens` | entrada em preparo | folha de sessão das sondagens, preenchida pelo pesquisador durante a sessão e registrada ao fim; não é registro e não se sobrescreve sem `--substituir` | `buscas sondar --base <sigla> --folha`; pesquisador preenche; `--lote` lê |
| `[saidas] anatomia`, `[saidas] anatomia_consultas` | saída | anatomia da perda: causa por semente e consultas por nível | `indicadores diagnosticar --recuperacao`, com os retornos |

Fora das entidades: `config.toml` (configuração dos scripts; pesquisador, nenhum subcomando
grava), `src/rsl/` (pacote de execução), `openspec/specs/` (requisitos dos scripts),
`.agents/skills/` (competências do agente) e `AGENTS.md` (contrato de trabalho do agente).

O que é **derivado do documento não vira arquivo**: questão, facetas, instrumentos,
strings, expressões, critérios e fontes são lidos do protocolo a cada execução, e a forma de
cada base, da pasta da base. Os demais instrumentos do RS Banyan e o portfólio não integram
este repositório.

### Registros e finalidades

| Registro | Guarda | Não guarda |
| --- | --- | --- |
| mensagem do commit | **decisões arquiteturais** da revisão — questão, escopo, critérios, método, estratégia de busca e emendas do protocolo —, com a decisão, o alcance, o fundamento e o impacto; a data e o autor vêm do git | decisão de instrumento, de ferramenta ou de redação; curadoria e manutenção de artefatos; correção de defeito; resultado de consulta ou de sondagem, quando nenhuma expressão muda; constatação de estado; contagem e resultado de conferência ou de autoteste |
| `execucoes.toml` das pastas das bases | **resultados da execução das consultas** nas bases: identificador, expressão, texto, filtros, data e hora, retorno, registros lidos, coleção e `estado` de cada execução | decisão; ação por fazer |
| bloco de resultados do `sondagens.toml` da pasta da base | **resultados das sondagens de sintaxe** — `[[resultados]]`, com selo, por `buscas sondar`: consultas, retornos, mensagem da interface, data e hora, leitura, observação e, quando há, a exportação (nome, SHA-256 e contagens); o resultado registrado é a evidência da sondagem | decisão; ação por fazer; edição à mão (o selo a reprova) |

O instantâneo da coleção do Zotero (`[temporarios] zotero`) e as respostas da OpenAlex e do Crossref
(`[temporarios] metadados`) não são registro de decisão nem de execução das buscas: são cache de
dado de semente lido de fonte externa, na pasta de temporários, fora do controle de versão.
O Zotero é a fonte; clone novo refaz o instantâneo e as respostas com
`sementes sincronizar --gravar`, e as análises imprimem a origem: a versão e a data e hora da
coleção viva, ou a data e hora do instantâneo com `--copia`. Do
conjunto-semente, só o juízo do pesquisador (`[protocolo] sementes`) é versionado. Nenhum dos
registros os transcreve.

- **Nenhum artefato guarda registro histórico** em cabeçalho ou comentário (quem aprovou,
  quando, o que se retirou): o artefato traz só o conteúdo vigente.
- A mensagem do commit **não transcreve contagem**. Número se calcula do artefato quando se precisa
  dele (`projeto mostrar --configuracao`, `protocolo validar`, `projeto validar --autoteste`), e o transcrito diverge na alteração seguinte. A
  mensagem nomeia o que mudou — os termos, as sementes, os critérios — e o valor de
  parâmetro decidido (limiar, teto, recorte), não o tamanho do que mudou. O resultado das
  conferências vai ao relato da change ou da tarefa, não à mensagem.

## Precedência

- **Uma fonte por dado.** Vocabulário, expressões, critérios e os parâmetros que declara vêm
  do protocolo; a forma da busca, da pasta da base (`adaptador.toml`, `sondagens.toml` e
  `estrategia.toml`); as exceções de
  flexão, do arquivo de exceções; o conjunto-semente, do arquivo de sementes; o resto, do
  `config.toml`. Não há cópia intermediária nem valor de parâmetro no
  código.
- O **grafo** de `[gestao] avaliacao` é o modelo legível por
  máquina do que cada componente arrasta; esta prosa continua normativa. Antes de registrar
  uma emenda que altere componente do grafo, `projeto mostrar --dependencias --componente COMPONENTE` lista os
  dependentes e a ação exigida (regenerar, remedir, revisar), e a mensagem do commit cita
  os componentes e as ações, sem transcrever contagem. O risco de divergência entre a prosa
  e o grafo permanece, e fica declarado: a conferência cobre as arestas de construção, não
  a prosa.
- O **protocolo** — `[protocolo] geral`, o protocolo de busca e `[protocolo] analise`
  (os arquivos TOML de `[protocolo]`, legíveis no consolidado `[relato] protocolo`, montado pelo
  modelo de `[gestao] modelo_protocolo`) — prevalece sobre qualquer formulação feita em
  outro documento; o plano remete a ele.
- Sobre o `config.toml`, o protocolo prevalece em todo parâmetro que declara; o padrão vale
  só quando o protocolo não o declara, e trecho presente e ilegível reprova, sem cair no
  padrão. Os parâmetros estruturais só existem no protocolo e no arquivo de sementes.
- O **histórico do git** (mensagens dos commits) é o único lugar das decisões; os `execucoes.toml` das pastas das bases são o lugar dos resultados das consultas nas bases; o bloco de
  resultados do `sondagens.toml` de cada pasta de base, o dos resultados das sondagens.
- A data **oficial** de execução consta **exclusivamente do cronograma**, que não integra
  este repositório; o `execucoes.toml` de cada base registra data e hora operacionais, como
  rastro técnico.
- Altera-se a fonte, não a saída: as planilhas e CSVs gravados pelos subcomandos se
  regeneram. O registro da validação não é saída de geração: é registro da consulta, nos
  campos do script, e do parecer do pesquisador, nos campos dele; a resposta bruta da
  consulta não é versionada, e a evidência vale até o parecer.
- **Saídas de geração** — a tabela "Strings de busca por faceta" do protocolo (STR
  visual), o `procedimento.md` de cada base, o catálogo do guia (`[guia] catalogo`) e o
  instantâneo da coleção de sementes — não se editam à mão: altera-se a fonte (quadro
  terminológico, pasta da base, guia, Zotero) e regenera-se, na ordem que
  o guia de procedimentos (`[guia] fluxo`) dá para cada passo. Saída editada à mão ou defasada da fonte
  reprova em `protocolo validar`, `buscas validar` ou `projeto gerar --catalogo`.
  Depois de editar o quadro (termo, contagem, palavra, `reducao` ou `subconjuntos`), `protocolo validar --termos` reprova
  nomeando as bases cujo procedimento traz o selo do quadro anterior (ou nenhum): executar
  `buscas gerar --gravar` e `buscas validar`, nessa ordem.
- O resultado de uma sondagem se registra só por `buscas sondar --retorno`; a situação dos
  elementos e o estado das capacidades são calculados dele.

## Convenções

- **Português do Brasil**, redação formal, objetiva e enxuta.
- **O identificador é a chave.** Tudo se identifica pelo código do protocolo — questões,
  facetas, strings, expressões, critérios, bases e sementes —, e não por posição.
- Referências normalizadas pela **ABNT NBR 6023**, cada uma com o seu estado de conferência.
- Datas de execução no **cronograma**; decisões na mensagem do commit.
- Nomeação dos arquivos de estudo: `Ano_DuasPrimeirasPalavras_TIPO_UltimoSobrenomeAutor`,
  com sufixo `_FICHA` para fichamentos.
- Arquivos gravados pelos subcomandos: `snake_case`, em português e sem acento, com o
  substantivo do conteúdo e, quando há um por chave, a chave em minúsculas
  (`fidelidade_wos_eb2.csv`, `sensibilidade_wos.toml`).

## Uso de IA

A assistência de inteligência artificial é declarada e registrada no histórico do repositório
(git): o commit que incorpora o resultado declara ferramenta, modelo e finalidade. A IA **não é autora**, conforme ICMJE e COPE. As regras de uso estão na
seção de uso de IA do plano (`[gestao.plano] uso_ia`).
