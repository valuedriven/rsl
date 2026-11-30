# Proposal

## Why

As medidas do projeto estão espalhadas por conferências e comandos isolados
(`configuracao mostrar`, `documentos conferir`, `dados conferir`, `projeto autoteste`,
`projeto pendencias`, `catalogo gerar`, `aderencia medir`, `conferencia fidelidade`,
`conferencia sensibilidade`, `conferencia simular`, `busca derivar`). Falta um dossiê único
que diga, por seção do protocolo, o que está consistente, o que não está e o que ainda não
foi medido — hoje essa avaliação é manual e não reproduzível.

Falta também uma visão geral do estado. Para saber onde o projeto está, o pesquisador executa
uma cadeia de comandos e combina as saídas à mão: um diz os parâmetros, outro as pendências
dos artefatos, outro o catálogo, outro as métricas. Nenhum responde, sozinho, "em que etapa
estou, o que existe, o que falta e qual é o próximo passo". O custo é alto e a leitura é
frágil: um artefato ausente faz concluir que a etapa não começou; uma métrica não medida some;
e a cadeia depende de o pesquisador saber qual comando rodar. A visão geral não pode ser um
script que encadeia comandos — precisa ser um subcomando único, somente leitura, que reusa as
verificações existentes e degrada quando um artefato falta.

Falta também tornar explícito o que uma mudança arrasta. A dependência entre questão,
facetas, quadro terminológico, strings, engine de derivação, adaptador por base, expressões,
procedimentos, execuções e métricas vive em prosa no `README.md`, e um defeito de mapa só
aparece por leitura: um documento presente e fora do mapa, como `docs/protocolo_analise.md`,
não é citado pelo `README.md`, pelo guia nem pela configuração; e a prosa pode descrever um
pipeline que o código já mudou. Sem um grafo declarado, a emenda de um termo pode deixar
dependentes defasados sem que ninguém veja, e um índice de qualidade pode ser lido como
avaliação científica quando mede outra coisa.

## What Changes

- **Diretriz de visão geral em comando único**: toda pergunta de estado — onde estou, o que
  existe, o que falta, o que está defasado, o que foi medido — passa a ser respondida por um
  comando só, somente leitura, que agrega as verificações existentes. Nenhuma visão geral
  depende de cadeia de comandos; artefato ausente vira `ausente`/`não medido`, não erro fatal
  (salvo configuração inválida ou protocolo ilegível).
- **Fonte nova `docs/avaliacao.toml`**, localizada por `[documentos] avaliacao`: grafo de
  componentes e arestas (`construcao`, `conferencia`, `manual`) e rubrica por seção, com
  critérios, tipo de verificação e pesos. O grafo distingue componente de protocolo
  (`FCT`, `CT`, `STR`, `EB`), de código (engine de derivação, adaptador por base) e de
  artefato (procedimento, execução, métrica). O arquivo é editado pelo pesquisador; o script
  não o grava.
- **`projeto panorama [--mapa|--etapas|--fluxo|--json]`**: visão geral em comando único.
  Painel padrão com etapa inferida e a sua evidência, artefatos presentes e ausentes,
  execuções registradas, métricas medidas e não medidas, pendências dos artefatos e
  pendências registradas, e próximo passo proposto. `--mapa` mostra o encadeamento
  fonte → saída, com o estado de cada componente; `--etapas` mostra os módulos e etapas com a
  evidência; `--fluxo` mostra as contagens disponíveis do fluxo, sem inventar triagem ou
  inclusão que não estejam no repositório; `--json` emite a mesma informação legível por
  máquina. O comando não grava, não acessa rede e não executa o autoteste por padrão.
- **`projeto avaliar [--detalhado] [--json] [--secao ID]`**: dossiê somente leitura com
  índice de consistência por seção e global, cobertura dos critérios, achados propostos,
  métricas de qualidade (aderência, fidelidade, sensibilidade, cobertura de campo e as demais
  da tabela de índices) e a lista do que não foi medido. A saída simples é o padrão; a
  detalhada acrescenta evidência por critério e o impacto na cascata. Métrica que lê
  execução registrada confere o texto submetido com o texto vigente da expressão; texto
  diferente ou ausente a marca como `defasado`, o critério reprova com a execução nomeada e
  o próximo passo é reexecutar a busca.
- **`projeto impacto COMPONENTE [--json]`**: fecho transitivo do que depende do componente
  alterado, com o tipo de cada aresta e a ação exigida (regenerar, remedir, revisar).
- **`projeto cascata [--json]`**: estado corrente das arestas, reusando as conferências que já
  existem; aresta `manual` é declarada como não detectável automaticamente e componente de
  código é declarado como provado pelo autoteste, não executado por padrão.
- **Gramática do arquivo novo** exibida por `documentos gramatica` e validada: componente
  citado existe no vocabulário declarado (protocolo, código ou artefato), `check` citado existe
  no registro, grafo acíclico e aresta `construcao` sem verificação que a imponha reprova.
- **Integração nas skills**: `revisar-projeto` passa a começar pelo panorama e a ler o dossiê,
  respondendo os critérios manuais; `registrar-decisao` consulta `projeto impacto` antes de
  fechar uma emenda.
- **Guia e catálogo** atualizados, com o panorama na primeira leitura e autoteste novo para
  rubrica inválida, grafo inválido e visão geral degradada.

O que a change **não** faz:

- não reimplementa conferência: o panorama e o dossiê agregam o que os comandos já calculam;
- não grava juízo como saída de geração: o comando imprime, a skill escreve o parecer;
- não substitui `data/pendencias.json`: o backlog do relatório é proposta local, e a promoção
  a `PDnn` continua sendo decisão do pesquisador;
- não rastreia passo a passo do guia: a etapa é inferida por evidência, não por checklist;
- não produz painel HTML nem acessa rede: as visualizações são texto e JSON;
- não mede validade científica, originalidade ou adequação da questão; mede **consistência
  verificável e estado**, e o relatório diz o que não mede;
- não substitui o protocolo de análise: `docs/protocolo_analise.md` entra como documento do
  projeto (`[documentos] protocolo_analise`) e aparece no panorama, mas as suas decisões de
  análise continuam sendo do pesquisador.

## Capabilities

### New Capabilities

- `avaliacao-do-projeto`: rubrica declarada, índice de consistência verificável, dossiê
  simples/detalhado/JSON, cobertura dos critérios e regra de "não medido" e "não aplicável".
- `cascata-dos-artefatos`: grafo declarado de componentes e arestas, impacto prospectivo,
  estado retrospectivo e validação das arestas contra as conferências existentes.
- `panorama-do-projeto`: visão geral em comando único, views `--mapa`, `--etapas` e `--fluxo`,
  JSON, degradação graciosa, distinção entre pendências e próximo passo proposto.

### Modified Capabilities

- `interface-de-comando`: os subcomandos canônicos passam a incluir `projeto panorama`,
  `projeto avaliar`, `projeto impacto` e `projeto cascata`; o arquivo de avaliação é
  localizado por `[documentos] avaliacao`.
- `gramatica-do-protocolo`: o contrato exibido por `documentos gramatica` ganha o grupo do
  arquivo `docs/avaliacao.toml`, com tabelas, campos, tipos e exigências, inclusive `fonte` do
  componente.

## Impact

- **Código**: `src/rsl/__main__.py` (quatro subcomandos novos), módulos novos de avaliação,
  cascata, panorama e estado/registro de verificações, `src/rsl/gramatica.py` (grupo novo),
  autoteste correspondente.
- **Documentos**: `docs/avaliacao.toml` (novo, fonte), `README.md` (primeira leitura, mapa e
  precedência), `docs/procedimentos.md` (primeira leitura, tabela de conferências
  transversais e bloco gerado do catálogo, regenerado).
- **Skills**: `revisar-projeto` e `registrar-decisao`.
- **Configuração**: chave nova `[documentos] avaliacao`, na regra de
  `caminhos-e-nomes-dos-artefatos` (nenhum documento localizado por caminho fixo no código);
  caminhos e limiares continuam vindo do `config.toml` e do protocolo.
- **Dependências**: as changes `caminhos-e-nomes-dos-artefatos`,
  `guia-unico-de-procedimentos`, `sensibilidade-em-toml-com-proposta`,
  `engine-e-adaptador` e `procedimentos-por-base-enxutos` já estão arquivadas; o grafo e o
  panorama leem o pipeline vigente (engine geral e adaptador por base), os caminhos da
  configuração, o catálogo do bloco gerado do guia e a classificação da sensibilidade no TOML
  da amostra.
