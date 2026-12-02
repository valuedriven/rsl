# RSL-01 — Representação do conhecimento sobre práticas educacionais e seus fatores situacionais

Revisão sistemática de literatura sobre modelos conceituais, ontologias e outros sistemas de
organização do conhecimento que representam formalmente práticas do processo de
ensino-aprendizagem e os fatores situacionais que condicionam a sua aplicação.

Conduzida pelo **RS Banyan**, com o **PRISMA** como diretriz de apresentação.

Este arquivo é a **porta de entrada** do repositório: como executar, onde fica cada coisa e
quem a escreve. **O que se faz, em que ordem e com que apoio** — módulos, etapas, passos,
comandos com os parâmetros e índices da busca — está em
[`docs/procedimentos.md`](docs/procedimentos.md). Nenhum dos dois repete o conteúdo dos
documentos que indexam.

## Como executar

Toda operação passa por um ponto de entrada único, a partir da raiz do projeto, com
**Python 3.11+** e só a biblioteca padrão:

```bash
PYTHONPATH=src python3 -m rsl <subcomando>     # ou, de dentro de src/: python3 -m rsl …
python3 -m rsl                                 # sem subcomando: a ajuda, com os códigos
python3 -m rsl <subcomando> -h                 # parâmetros de cada subcomando
```

O controle terminológico tem dois comandos: `termos validar`, que nunca faz requisição
(lista por bloco de verificação, CT e termo, com a sugestão de cada ocorrência e, depois dos
blocos, a seção das STRs, que relata a diferença entre a STR do protocolo e a gerada do
quadro, sem reprovar; com `--gravar`, sincroniza o registro, aplica as ações ao quadro e
regenera as STRs divergentes, mesmo sem ação sobre o quadro, sem busca), e `termos buscar`
(`--gravar`: com o quadro
completo, consulta o que falta, grava e lista, e com pendência na etapa 1 para sem rede;
`--sugerir` e `--versao`: candidatos dos instrumentos, sem gravar). O detalhe termo a termo
da STR é de `strings gerar`, diagnóstico e reparo manual, fora do passo; a lista canônica e
a ajuda de cada subcomando saem de
`python3 -m rsl <grupo> -h`.

Nos documentos, os comandos aparecem como `python3 -m rsl …`, com `src/` no caminho de
importação. A configuração é `config.toml`, na raiz; a variável de ambiente `RSL_CONFIG`
aponta outro arquivo, para ensaio e autoteste. O que cada chave significa está nos
comentários do próprio `config.toml`; a forma que o leitor exige do protocolo, dos procedimentos de busca e
do arquivo de sementes, do guia de procedimentos, em `python3 -m rsl documentos gramatica`; o
valor em uso de cada parâmetro e a
sua origem, em `python3 -m rsl configuracao mostrar`. O mapeamento de cada passo do guia às
skills e aos comandos, conferido contra as skills e o parser, sai de
`python3 -m rsl catalogo gerar` (ensaio; `--gravar` regrava o bloco gerado no fim do guia).

Os dados das sementes ficam na coleção do Zotero de `[zotero]` (`seeds_library` e
`seeds_collection`), numa biblioteca própria, separada da das buscas, e `sementes
sincronizar` é o único subcomando que acessa essa coleção. O arquivo de sementes comanda a
coleção: `sementes sincronizar` acrescenta à coleção o item da biblioteca com o DOI da
semente, cria o item pelo registro do DOI (Crossref ou, na falta, OpenAlex) quando a
biblioteca não o tem e retira da coleção, nunca da biblioteca, o item fora do arquivo; sem
`--gravar`, só imprime o plano, e com `--gravar` alinha a coleção e encadeia a cópia da
coleção, os metadados (OpenAlex e, para o resumo que falta, Crossref) e o complemento do
Zotero. A via de
acesso, para ler e para escrever, é a de `[zotero] acesso`: `local` (o Zotero aberto na
máquina do pesquisador, com o acesso local habilitado nas preferências, sem chave) ou `web`
(a API web, com a chave).
Nenhum subcomando troca de via sozinho: pedido recusado numa via sai com FONTE_EXTERNA, sem
repetir pela outra. Na via local, o Zotero fechado também sai com FONTE_EXTERNA, e a mensagem
diz que ele tem de estar aberto com o acesso local habilitado.

A chave da API web só se exige na via `web`. Ela é emitida pelo pesquisador, com escrita só
na biblioteca de grupo, e fica fora do controle de versão: na variável de ambiente
`ZOTERO_API_KEY` ou, na falta dela, na linha `ZOTERO_API_KEY=<chave>` do `.env` da raiz. O
`.env` tem de estar no `.gitignore`; se não estiver, a leitura é recusada com CONFIGURACAO. A
chave nunca se grava em arquivo versionado nem se imprime, e em relato aparecem só os quatro
últimos caracteres. Na via `web`, sem a chave, os subcomandos que acessam o Zotero saem com CONFIGURACAO e
os demais funcionam, porque leem a cópia da coleção em `[dados] zotero`, sem rede. Antes de
`sementes sincronizar` pela via `web`, sincronizar o cliente do Zotero
com o servidor: a API web não vê edição que o cliente ainda não enviou ao servidor.

A premissa é manter a mesma via em toda a sessão: as versões que a cópia registra só valem na
via que a leu. `sementes sincronizar --gravar` regrava a cópia pela via configurada antes do
complemento e avisa quando a via mudou desde a cópia anterior (a cópia sem via registrada
conta como `web`).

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

Os registros recuperados nas bases ficam na coleção das buscas, de chave `[zotero]
search_collection`, na raiz da biblioteca de `[zotero] search_library`. As quatro chaves de
`[zotero]` — `seeds_library` e `seeds_collection`, `search_library` e `search_collection` —
são obrigatórias: cada biblioteca vale só na forma `groups/<id>` ou `users/<id>` (o endereço
da biblioteca no site não vale), e cada coleção, só pela chave do Zotero, de oito caracteres
maiúsculos. Não há padrão entre os dois pares: as sementes e as buscas podem estar em
bibliotecas diferentes, e cada uma se declara. Dentro da coleção das buscas, há uma
subcoleção por base, nomeada pela sigla, e, dentro dela, uma coleção por execução, cujo nome
começa pelo identificador da execução; as duplicatas movidas pelo script ficam na subcoleção
`duplicatas`. As duas chaves de busca entram no `config.toml` depois de o pesquisador criar a
coleção. Chave fora da forma reprova a carga com CONFIGURACAO; par biblioteca+chave
inexistente, ou chave de subcoleção no lugar da coleção das buscas, sai com DADOS antes de
qualquer leitura ou escrita. `busca importar` importa a exportação para a coleção da execução
e grava o cache da exportação original em `[dados] execucoes`. Os subcomandos de análise e de
conferência não consultam o Zotero: leem esse cache. Cache ausente no disco sai com DADOS e se
recompõe com `busca obter`, que reúne a coleção viva e os itens movidos para `duplicatas`.

### Primeira leitura do estado

Para saber onde o projeto está, o que existe, o que falta, o que está defasado e o que foi
medido, a primeira leitura é **um comando só**, somente leitura, que não grava arquivo, não
acessa rede e não exige outra conferência antes:

```bash
python3 -m rsl projeto panorama
python3 -m rsl projeto panorama --mapa      # encadeamento fonte → saída, com o estado
python3 -m rsl projeto panorama --etapas    # módulos e etapas com a evidência
python3 -m rsl projeto panorama --fluxo     # identificados, duplicatas e únicos por base
python3 -m rsl projeto avaliar              # dossiê de consistência pela rubrica
python3 -m rsl projeto avaliar --detalhado --secao busca
```

Artefato ausente vira `ausente`/`não medido`, não erro fatal; só `config.toml` inválido e
protocolo ilegível interrompem. O panorama mostra o **estado**; o dossiê mede a
**consistência verificável** pela rubrica e não é nota de qualidade científica. O grafo e a
rubrica são dados do projeto, em `docs/avaliacao.toml` (`[documentos] avaliacao`), editados
pelo pesquisador; nenhum subcomando grava esse arquivo.

### Códigos de saída

Todo subcomando termina com um destes códigos, e toda saída diferente de OK termina com uma
linha que nomeia o código. Com `--json`, essa linha vai para o stderr e o stdout fica só com
o objeto legível por máquina:

| Código | Nome | Quando |
| --- | --- | --- |
| 0 | OK | a operação terminou e nada reprovou |
| 1 | REPROVADO | uma conferência ou condição de aceite reprovou o conteúdo |
| 2 | USO | argumento ou subcomando inválido |
| 3 | CONFIGURACAO | `config.toml` ausente, inválido ou incompleto, ou protocolo inexistente |
| 4 | PROTOCOLO_ILEGIVEL | protocolo, fonte de procedimento de busca, arquivo de sementes, de exceções de flexão, resultado de sondagem ou arquivo de avaliação fora da gramática que o leitor exige |
| 5 | DADOS | arquivo alimentado, exportação ou arquivo de entrada ausente ou ilegível |
| 6 | PARCIAL | autoteste sem falha, com casos não executados |
| 7 | FONTE_EXTERNA | fonte externa com erro, bloqueio, captcha ou limite excedido |

Quando mais de uma condição ocorre, vale a mais grave: CONFIGURACAO, PROTOCOLO_ILEGIVEL,
DADOS, FONTE_EXTERNA, REPROVADO, PARCIAL.

## Mapa

Cada caminho aparece uma vez. Caminho marcado *sob demanda* é criado quando o primeiro
arquivo chega. Os caminhos de `data/` vêm de `[dados]`; os de `analise/`, de `[analise]`; os
de `tmp/`, de `[dados] temporarios`, dos caches de `[dados]` e de `[saidas]`; o protocolo, da
chave `protocolo`; e o plano, as informações gerais, o guia de procedimentos, as sementes, a
rubrica e os procedimentos de busca, de `[documentos]`, todos do `config.toml`. `documentos conferir`
reprova a chave de `[documentos]` que aponta arquivo ausente. Os documentos
citam esses arquivos pela chave, não pelo caminho.

| Caminho | O que contém | Quem escreve |
| --- | --- | --- |
| `docs/plano.md` (`[documentos] plano`) | plano: contexto, objetivos, base metodológica, escopo, cronograma, recursos, custos, qualidade, riscos e uso de IA | pesquisador |
| `docs/informacoes_gerais.md` (`[documentos] informacoes_gerais`) | protocolo, informações gerais: tópicos preliminares, delimitação do assunto e objeto | pesquisador |
| `docs/protocolo_analise.md` (`[documentos] protocolo_analise`) | protocolo de análise: parâmetros de análise dos artefatos (cobertura conceitual, granularidade, formalização, avaliação, limitações), síntese dos resultados, busca retrospectiva e rastreabilidade; fonte da análise de conteúdo (M4/E1) | pesquisador; a skill `analisar-conteudo-dos-estudos` aplica |
| `docs/protocolo_busca.md` (`protocolo`) | protocolo de busca: questão, facetas, controle terminológico, strings, expressões, critérios, fontes, conjunto-semente, procedimentos, instrumentos e ferramentas; fonte única dos parâmetros que declara | pesquisador; a tabela "Strings de busca por faceta", `termos validar --gravar`, a partir do quadro terminológico |
| `docs/conjunto_semente.toml` (`[documentos] sementes`) | conjunto-semente, uma tabela `[[sementes]]` por estudo, com o controle e o juízo do pesquisador; os dados de cada semente ficam no Zotero, ligados pelo DOI | pesquisador; nenhum subcomando grava |
| `buscas/<sigla>/` (`[documentos] buscas`) | pasta de cada base, fechada, com quatro arquivos de nome fixo; esquema em `documentos gramatica` | ver os quatro abaixo; base nova começa por `busca iniciar`, que cria os três editáveis |
| `buscas/<sigla>/adaptador.toml` | o que a base faz: elementos de sintaxe (`[[sintaxe]]`), regras de montagem, capacidades do adaptador (`[adaptador]`, cada uma com o elemento que a sustenta) e `[prosa] notas_sintaxe`; a situação de elemento com sondagem e o estado das capacidades são calculados, não se escrevem | pesquisador e agente, a pedido |
| `buscas/<sigla>/sondagens.toml` | roteiros das sondagens (`[[sondagens]]`) e, no bloco delimitado do fim, os resultados registrados, com selo | roteiro: pesquisador e agente, a pedido; bloco de resultados: só `busca sondar` |
| `buscas/<sigla>/estrategia.toml` | o que se decide fazer na base: critérios, declaração de cobertura com `plural`, `teto` e as classes de derivação, redução, composição, consultas de campo, subconjuntos, forma radical, curadas, execução, sementes, ressalvas e a prosa de execução (`como_executar`, obrigatório, e os opcionais) | pesquisador e agente, a pedido |
| `buscas/<sigla>/procedimento.md` | procedimento de busca de cada base, inteiro, em sete seções: estado de verificação da sintaxe e capacidades, critérios, strings e cobertura, expressões e consultas, conjunto-semente e aderência, execução e ressalvas, sondagens pendentes e registradas; saída de geração, não se edita à mão | `busca gerar --gravar`, a partir dos três arquivos da pasta, do protocolo, do arquivo de sementes e do de exceções |
| `docs/procedimentos.md` (`[documentos] guia`) | guia de procedimentos: módulos, etapas e passos, com fonte, script, skill e apoio; fonte do catálogo de apoio, que fica no bloco gerado no fim do arquivo | pesquisador e agente, a pedido; o bloco gerado, `catalogo gerar --gravar` |
| `docs/avaliacao.toml` (`[documentos] avaliacao`) | rubrica e grafo do projeto: versão, faixas, componentes (protocolo, código e artefato), arestas (`construcao`, `conferencia`, `manual`) e seções com critérios e pesos; esquema em `documentos gramatica` | pesquisador; nenhum subcomando grava |
| `config.toml` | configuração dos scripts | pesquisador; nenhum subcomando grava |
| `src/rsl/` | pacote de execução | — |
| `openspec/specs/` | requisitos dos scripts | — |
| `.agents/skills/` | competências metodológicas e operacionais do agente | — |
| `AGENTS.md` | contrato de trabalho do agente | — |

Os dados ficam em três lugares, um por natureza de arquivo, e a configuração reprova a chave
fora do seu lugar:

- **registro** alimentado, em `data/` (`[dados] pasta`), versionado e fechado: `dados
  conferir` reprova todo arquivo ou pasta nele que não seja o de uma chave de `[dados]` nem um
  de `[dados] reservados`; a evidência dos termos e das sondagens está dentro dos registros,
  sem arquivo à parte;
- **juízo** do pesquisador sobre os resultados, em `analise/` (`[analise] pasta`), versionado:
  a configuração reprova a pasta dentro dos temporários ou listada no `.gitignore`;
- **saída** regenerável e **cache**, em `tmp/` (`[dados] temporarios`), fora do controle de
  versão: a configuração reprova a pasta fora do `.gitignore` e o cache ou a saída fora dela.

| Caminho | Natureza | O que contém | Quem escreve |
| --- | --- | --- | --- |
| `data/historico.md` (`[dados] reservados`) | registro | decisões arquiteturais, inclusive emendas | pesquisador; agente, a pedido |
| `data/pendencias.json` (`[dados] reservados`) | registro | ações ainda a executar, `PDnn` | pesquisador; agente, a pedido |
| `data/consulta_bases.json` (`[dados] registro`) — *sob demanda* | registro | execuções das bases: por base e por execução, identificador, expressão, texto completo, filtros, data e hora, retorno, registros lidos e coleção do Zotero | pesquisador, `busca importar` |
| `data/validacao_terminologica.toml` (`[dados] validacao`) — *sob demanda* | registro | registro da validação terminológica: uma tabela `[[termos]]` por termo do quadro (faceta, idioma, termo), sincronizada com o quadro, com data da consulta, recomendação (`descritor` ou `sinônimo`), termos recomendados (cada um com o instrumento entre parênteses, do mais ao menos semelhante ao termo buscado, ou `["sem sugestões"]`), o parecer do ReT, que o script preenche com `ok` só no termo sem sugestões, e o termo adotado, que o script preenche com o primeiro recomendado quando o parecer é `ok` e o campo está vazio; termo com data de consulta fica congelado, e a tabela de termo retirado sai na sincronização | `termos validar --gravar` (sincronização) e `termos buscar --gravar` (consulta); pesquisador, só os campos `parecer_ReT` e `termo_adotado` |
| `data/flexoes.toml` (`[dados] flexoes`) | registro | exceções de flexão de número dos termos das STR, por idioma (irregular, não contável, vetada), cada uma com a origem | pesquisador; agente, a pedido, com revisão antes de gravar |
| `analise/sensibilidade_<base>.toml` (`[analise] sensibilidade`) — *sob demanda* | juízo | amostra da sonda a classificar: uma tabela `[[amostra]]` por registro, com `chave`, `elegivel` e `nota` (do pesquisador) e título, ano e DOI (calculados), em ordem de leitura; `[[fora_da_amostra]]` guarda a classificação de chave que deixou a amostra sem deixar a perda; a regravação preserva a classificação das chaves que continuam na perda e relata a das que saíram | `conferencia sensibilidade`; classificação pelo pesquisador, nos campos `elegivel` e `nota` |
| `tmp/` (`[dados] temporarios`) — *sob demanda* | saída e cache | o que se obtém do Zotero, as saídas regeneráveis e as exportações usadas nas sondagens; regenerável, fora do controle de versão | subcomandos que obtêm do Zotero ou gravam saídas |
| `tmp/execucoes/<sigla>/<identificador>.ris` (`[dados] execucoes`) — *sob demanda* | cache | exportação original de cada execução, gravada no registro e recomposta por `busca obter` | `busca importar`; `busca obter` |
| `tmp/zotero_sementes.json` (`[dados] zotero`) — *sob demanda* | cache | cópia da coleção de sementes do Zotero: resposta bruta, lida pela via de `[zotero] acesso`, com biblioteca, coleção, versão da biblioteca, via e data e hora da leitura; os comandos de análise a leem em vez de consultar o Zotero | `sementes sincronizar --gravar` |
| `tmp/metadados/openalex/` e `tmp/metadados/crossref/` (`[dados] metadados`) — *sob demanda* | cache | respostas brutas da OpenAlex e do Crossref por semente, `<DOI normalizado>.json` (ou o marcador `.404`), nomeadas pelo DOI e não pelo `id` | `sementes sincronizar` (o registro do DOI da semente sem item; com `--gravar`, também a etapa de metadados) |
| `tmp/restauracao/` (`[dados] restauracao`) — *sob demanda* | cache | pontos de restauração da coleção de sementes, gravados antes da primeira escrita de `sementes sincronizar --gravar` (alinhamento e complemento) | `sementes sincronizar --gravar` |
| `tmp/sondagens/<sigla>/` (`[dados] temporarios`) — *sob demanda* | cache | exportações usadas nas sondagens de exportação, identificadas pelo SHA-256 no resultado registrado; num clone, ausentes | pesquisador, ao exportar; `busca sondar --exportacao` lê |
| `tmp/registros.csv`, `tmp/contagens_busca.csv`, `tmp/ordem_triagem.csv` (`[saidas]`) — *sob demanda* | saída | registros com pertinência e marcas, contagens por base e expressão, ordem da 1ª filtragem | `busca derivar` |
| `tmp/fidelidade_<base>_<expressao>.csv` (`[saidas] fidelidade`) — *sob demanda* | saída | divergências entre derivação e execução direta | `conferencia fidelidade` |
| `tmp/indicadores_busca.md` (`[saidas] indicadores`) — *sob demanda* | saída | relatório dos indicadores de qualidade da busca, por base e na união: aderência, calibração, sensibilidade, fração elegível, fidelidade, fração cega e integridade, com numerador, denominador, limiar e origem; sem rede nem Zotero | `busca indicadores` |
| `tmp/candidatos_<base>.csv` (`[saidas] candidatos`) — *sob demanda* | saída | termos candidatos da amostra classificada, com elegíveis, não elegíveis e acréscimo | `conferencia simular` |
| `tmp/leitura_sensibilidade_<base>.md` (`[saidas] leitura_sensibilidade`) — *sob demanda* | saída | visão de leitura da amostra: título, ano, DOI, palavras-chave, resumo e semelhança com as sementes, na ordem de leitura; o resumo não vai ao arquivo versionado | `conferencia sensibilidade` |
| `tmp/perda_<base>.csv` (`[saidas] perda`) — *sob demanda* | saída | todos os registros da perda, com chave, ano, título e DOI, na ordem do título | `conferencia sensibilidade` |
| `tmp/anatomia_<base>.csv`, `tmp/anatomia_consultas_<base>.csv` (`[saidas] anatomia`, `[saidas] anatomia_consultas`) — *sob demanda* | saída | anatomia da perda: causa por semente e consultas por nível | `aderencia diagnosticar`, com os retornos |

O que é **derivado do documento não vira arquivo**: questão, facetas, instrumentos,
strings, expressões, critérios e fontes são lidos do protocolo a cada execução, e a forma de
cada base, da pasta da base (`buscas/<sigla>/`). Em `data/` fica só o que se alimenta; em
`analise/`, o juízo do pesquisador sobre os resultados; em `tmp/`, o que se regenera.
Os demais instrumentos do RS Banyan e o portfólio não integram este repositório.

### Três registros, três finalidades

| Registro | Guarda | Não guarda |
| --- | --- | --- |
| `data/historico.md` | só **decisões arquiteturais** da revisão — questão, escopo, critérios, método, estratégia de busca e emendas do protocolo —, em entrada curta: data, decisão, alcance e fundamento | decisão de instrumento, de ferramenta ou de redação; curadoria e manutenção de artefatos; correção de defeito; ação por fazer; resultado de consulta ou de sondagem, ainda que confirme ou derrube uma regra do procedimento de busca, quando nenhuma expressão muda; constatação de estado — que decisões anteriores já estão aplicadas, que uma etapa terminou, que nada falta —; encerramento de pendência sem decisão arquitetural nova; contagem — de termos, de sementes, de caracteres, de casos — e resultado de conferência ou de autoteste |
| `data/pendencias.json` | **ações ainda a executar**, e só elas, com `id`, `origem`, o que bloqueia, ação sugerida e responsável | ação concluída ou descartada; decisão; resultado de consulta |
| `data/consulta_bases.json` | **resultados da execução das consultas** nas bases: identificador, expressão, texto, filtros, data e hora, retorno, registros lidos e coleção de cada execução | decisão; ação por fazer |
| bloco de resultados de `buscas/<sigla>/sondagens.toml` | **resultados das sondagens de sintaxe** — `[[resultados]]`, com selo, por `busca sondar`: consultas, retornos, mensagem da interface, data e hora, leitura, observação e, quando há, a exportação (nome, SHA-256 e contagens); o resultado registrado é a evidência da sondagem | decisão; ação por fazer; edição à mão (o selo a reprova) |

A cópia da coleção do Zotero (`[dados] zotero`) e as respostas da OpenAlex e do Crossref
(`[dados] metadados`) não são registro de decisão nem de execução das buscas: são cache de
dado de semente lido de fonte externa, na pasta de temporários, fora do controle de versão.
O Zotero é a fonte; clone novo refaz a cópia e as respostas com
`sementes sincronizar --gravar`, e as análises imprimem a versão e a data e hora da cópia lida. Do
conjunto-semente, só o juízo do pesquisador (`[documentos] sementes`) é versionado. Nenhum dos
três registros os transcreve.

- **Nenhum artefato guarda registro histórico** em cabeçalho ou comentário (quem aprovou,
  quando, o que se retirou): o artefato traz só o conteúdo vigente.
- Pendência resolvida ou descartada **sai** de `data/pendencias.json`; não se arquiva. O que
  a encerrou vai ao seu registro antes da exclusão: a decisão arquitetural, inclusive a de
  descartar, ao histórico, que cita o `id`; o resultado de consulta, ao registro das
  execuções, e o de sondagem, ao bloco de resultados do `sondagens.toml` da base, por
  `busca sondar`. Encerramento que não decide nada de
  arquitetura — a sondagem respondeu, a constatação foi feita, a ação foi executada — **não
  gera entrada no histórico**: a exclusão da pendência e o controle de versão bastam. O `id` de
  pendência excluída não se reutiliza.
- A pendência remete à sua `origem` (fonte do procedimento de busca, protocolo, plano, comando) em vez de copiar o
  conteúdo dela.
- O histórico **não transcreve contagem**. Número se calcula do artefato quando se precisa
  dele (`configuracao mostrar`, `documentos conferir`, `projeto autoteste`), e o transcrito diverge na alteração seguinte. A
  entrada nomeia o que mudou — os termos, as sementes, os critérios — e o valor de
  parâmetro decidido (limiar, teto, recorte), não o tamanho do que mudou. O resultado das
  conferências vai ao relato da change ou da tarefa, não ao histórico.

## Precedência

- **Uma fonte por dado.** Vocabulário, expressões, critérios e os parâmetros que declara vêm
  do protocolo; a forma da busca, da pasta da base (`adaptador.toml`, `sondagens.toml` e
  `estrategia.toml`); as exceções de
  flexão, do arquivo de exceções; o conjunto-semente, do arquivo de sementes; o resto, do
  `config.toml`. Não há cópia intermediária nem valor de parâmetro no
  código.
- O **grafo** de `docs/avaliacao.toml` (`[documentos] avaliacao`) é o modelo legível por
  máquina do que cada componente arrasta; esta prosa continua normativa. Antes de registrar
  uma emenda que altere componente do grafo, `projeto impacto COMPONENTE` lista os
  dependentes e a ação exigida (regenerar, remedir, revisar), e a entrada do histórico cita
  os componentes e as ações, sem transcrever contagem. O risco de divergência entre a prosa
  e o grafo permanece, e fica declarado: a conferência cobre as arestas de construção, não
  a prosa.
- O **protocolo** — `docs/informacoes_gerais.md` e
  `docs/protocolo_busca.md` — prevalece sobre qualquer formulação feita em
  outro documento; o plano remete a ele.
- Sobre o `config.toml`, o protocolo prevalece em todo parâmetro que declara; o padrão vale
  só quando o protocolo não o declara, e trecho presente e ilegível reprova, sem cair no
  padrão. Os parâmetros estruturais só existem no protocolo e no arquivo de sementes.
- O **histórico** é o único lugar das decisões; `data/pendencias.json`, das ações por
  fazer; `data/consulta_bases.json`, dos resultados das consultas nas bases; o bloco de
  resultados do `sondagens.toml` de cada pasta de base, dos resultados das sondagens.
- A data **oficial** de execução consta **exclusivamente do cronograma**, que não integra
  este repositório; `data/consulta_bases.json` registra data e hora operacionais, como
  rastro técnico.
- Altera-se a fonte, não a saída: as planilhas e CSVs gravados pelos subcomandos se
  regeneram. O registro da validação não é saída de geração: é registro da consulta, nos
  campos do script, e do parecer do pesquisador, nos campos dele; a resposta bruta da
  consulta não é versionada, e a evidência vale até o parecer.
- O registro da validação é sincronizado com o quadro por `termos validar --gravar`, sem
  busca, que regrava uma tabela por termo do quadro e retira a de termo retirado, sem
  histórico; a busca efetiva é de `termos buscar --gravar`.
  `documentos conferir` reprova o registro em disco dessincronizado, nomeando os termos
  ausentes e excedentes.
- A linha "Descritores correspondentes" só é cobrada com reprovação quando a validação está
  completa (todo termo do quadro com parecer do ReT); antes, a divergência é relatada.
- A tabela **"Strings de busca por faceta"** do protocolo é saída de geração: cada STR é a
  união dos termos do quadro terminológico da faceta — as três linhas, regra de
  `geracao-das-strings` —, menos os subsumidos. É a **STR visual**, leitura básica do CT, e
  não a string executável. Depois dela, o engine deriva o singular e as variantes de padrão
  e o adaptador da base escolhe as classes de `[cobertura] derivacoes` e aplica as
  capacidades de `[adaptador]`; a STR por base é o que vai ao procedimento. Altera-se o
  quadro, e a ordem é quadro → `termos validar --gravar` (STR gravada; o detalhe termo a
  termo é de `strings gerar`) → fonte do
  procedimento → `busca gerar` (ensaio, revisado) → `busca gerar --gravar` →
  `documentos conferir`. STR editada à mão, ou defasada do quadro, reprova em
  `documentos conferir`; variante de classe não declarada também.
- O **procedimento de busca** de cada base (`buscas/<sigla>/procedimento.md`) é saída de
  geração: altera-se um dos três arquivos editáveis da pasta da base, o arquivo de exceções
  ou o de sementes, e regenera-se. Procedimento editado à mão, ou defasado da fonte, reprova
  em `documentos conferir`; a pasta da base é fechada, e arquivo estranho nela também
  reprova. O resultado de uma sondagem se registra por `busca sondar` com `--retorno`, que grava só o
  bloco de resultados do `sondagens.toml`, com selo, e não há mudança a levar à fonte: a
  situação de cada elemento que aponta sondagem, a citação e o estado de cada capacidade são
  calculados do resultado registrado; depois, regenera-se. O adaptador aplica só capacidade
  `medido` ou `documentado`, e a estratégia que usa capacidade sem lastro reprova a base até
  a sondagem que a sustenta ter resultado. Sondagem refeita substitui o resultado anterior.
  O procedimento traz, na §7, o roteiro completo só das sondagens sem resultado, as que
  sustentam capacidade usada primeiro; as registradas vão a uma tabela, e o roteiro de uma
  delas, para executá-la ou refazê-la, sai por `busca sondar <sigla> SDn`, sem `--retorno`,
  impresso e sem gravar.
- O **bloco gerado do catálogo de apoio**, no fim do guia de procedimentos, é saída de
  geração. Altera-se o guia — ou cria-se, renomeia-se ou retira-se uma skill ou um comando —,
  e a ordem é guia → `catalogo gerar` (ensaio e conferência) → `catalogo gerar --gravar`.
  Bloco editado à mão, ou defasado do guia, reprova em `catalogo gerar`; marcador de início
  ou de fim ausente, repetido ou fora de ordem termina com DADOS.
- A **cópia da coleção de sementes** (`[dados] zotero`) é saída de leitura do Zotero: o dado
  se corrige no Zotero, e a ordem é Zotero (cliente sincronizado com o servidor, na via
  `web`) → `sementes sincronizar --gravar`, cuja cópia relata o
  acrescentado, o retirado e o alterado antes de gravar. Cópia editada à mão some na leitura
  seguinte.

## Convenções

- **Português do Brasil**, redação formal, objetiva e enxuta.
- **O identificador é a chave.** Tudo se identifica pelo código do protocolo — questões,
  facetas, strings, expressões, critérios, bases e sementes —, e não por posição.
- Referências normalizadas pela **ABNT NBR 6023**, cada uma com o seu estado de conferência.
- Datas de execução no **cronograma**; decisões em `data/historico.md`.
- Nomeação dos arquivos de estudo: `Ano_DuasPrimeirasPalavras_TIPO_UltimoSobrenomeAutor`,
  com sufixo `_FICHA` para fichamentos.
- Arquivos gravados pelos subcomandos: `snake_case`, em português e sem acento, com o
  substantivo do conteúdo e, quando há um por chave, a chave em minúsculas
  (`fidelidade_wos_eb2.csv`, `sensibilidade_wos.toml`).

## Uso de IA

A assistência de inteligência artificial é declarada e registrada ação a ação no LOG_IA,
apêndice do protocolo. A IA **não é autora**, conforme ICMJE e COPE. As regras de uso estão em
`docs/plano.md`, seção 8.
