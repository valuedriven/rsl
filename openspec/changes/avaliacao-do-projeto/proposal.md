# Proposal

## Why

As medidas do projeto estão espalhadas por conferências e comandos isolados
(`documentos conferir`, `dados conferir`, `projeto autoteste`, `projeto pendencias`,
`aderencia medir`, `conferencia fidelidade`, `conferencia sensibilidade`, `busca derivar`).
Falta um dossiê único que diga, por seção do protocolo, o que está consistente, o que não
está e o que ainda não foi medido — hoje essa avaliação é manual e não reproduzível.

Falta também tornar explícito o que uma mudança arrasta. A dependência entre questão,
facetas, quadro terminológico, strings, expressões, procedimentos, execuções e métricas vive
em prosa no `README.md`, e uma referência órfã — como `docs/parametros_complementares.md`,
citada no mapa, no guia e no catálogo e ausente da árvore — só aparece por leitura. Sem um
grafo declarado, a emenda de um termo pode deixar dependentes defasados sem que ninguém veja,
e um índice de qualidade pode ser lido como avaliação científica quando mede outra coisa.

## What Changes

- **Fonte nova `docs/avaliacao.toml`**: grafo de componentes e arestas (`construcao`,
  `conferencia`, `manual`) e rubrica por seção, com critérios, tipo de verificação e pesos.
  O arquivo é editado pelo pesquisador; o script não o grava.
- **`projeto avaliar [--detalhado] [--json] [--secao ID]`**: dossiê somente leitura com
  índice de consistência por seção e global, cobertura dos critérios, achados propostos,
  métricas de qualidade (aderência, fidelidade, sensibilidade, cobertura de campo) e a lista
  do que não foi medido. A saída simples é o padrão; a detalhada acrescenta evidência por
  critério e o impacto na cascata.
- **`projeto impacto COMPONENTE [--json]`**: fecho transitivo do que depende do componente
  alterado, com o tipo de cada aresta e a ação exigida (regenerar, remedir, revisar).
- **`projeto cascata [--json]`**: estado corrente das arestas, reusando as conferências que já
  existem; aresta `manual` é declarada como não detectável automaticamente.
- **Gramática do arquivo novo** exibida por `documentos gramatica` e validada: componente
  citado existe no protocolo, `check` citado existe no código, grafo acíclico e aresta
  `construcao` sem verificação que a imponha reprova.
- **Integração nas skills**: `revisar-projeto` passa a ler o dossiê e a responder os critérios
  manuais; `registrar-decisao` consulta `projeto impacto` antes de fechar uma emenda.
- **Guia e catálogo** atualizados, com autoteste novo para rubrica inválida e grafo inválido.

O que a change **não** faz:

- não reimplementa conferência: o dossiê agrega o que os comandos já calculam;
- não grava juízo como saída de geração: o comando imprime, a skill escreve o parecer;
- não substitui `data/pendencias.json`: o backlog do relatório é proposta local, e a promoção
  a `PDnn` continua sendo decisão do pesquisador;
- não mede validade científica, originalidade ou adequação da questão; mede **consistência
  verificável**, e o relatório diz isso.

## Capabilities

### New Capabilities

- `avaliacao-do-projeto`: rubrica declarada, índice de consistência verificável, dossiê
  simples/detalhado/JSON, cobertura dos critérios e regra de "não medido" e "não aplicável".
- `cascata-dos-artefatos`: grafo declarado de componentes e arestas, impacto prospectivo,
  estado retrospectivo e validação das arestas contra as conferências existentes.

### Modified Capabilities

- `interface-de-comando`: os subcomandos canônicos passam a incluir `projeto avaliar`,
  `projeto impacto` e `projeto cascata`.
- `gramatica-do-protocolo`: o contrato exibido por `documentos gramatica` ganha o grupo do
  arquivo `docs/avaliacao.toml`, com tabelas, campos, tipos e exigências.

## Impact

- **Código**: `src/rsl/__main__.py` (três subcomandos), módulos novos de avaliação e de
  cascata, `src/rsl/gramatica.py` (grupo novo), autoteste correspondente.
- **Documentos**: `docs/avaliacao.toml` (novo, fonte), `README.md` (mapa e precedência),
  `docs/procedimentos.md` (passo e tabela de conferências transversais),
  `docs/catalogo_de_apoio.md` (regenerado).
- **Skills**: `revisar-projeto` e `registrar-decisao`.
- **Configuração**: nenhuma chave nova; caminhos e limiares continuam vindo do `config.toml`
  e do protocolo. O caminho de `docs/avaliacao.toml` é o único literal novo, porque o arquivo
  é fonte estrutural.
- **Dependências**: nenhuma bloqueante. Se `avaliacao-dos-resultados-da-busca` mover as
  saídas para `analise/` e `tmp/`, o dossiê lê os caminhos da configuração e não fixa pasta.
