# Tasks

## 1. Fonte e gramática

- [ ] 1.1 Acrescentar `[documentos] avaliacao` ao esquema e ao `config.toml` (verificar com `configuracao mostrar` e com a reprovação de arquivo ausente de `documentos conferir`) e criar `docs/avaliacao.toml` com `versao`, `[faixas]`, `[[componentes]]`, `[[arestas]]`,
  `[[secoes]]` e `[[secoes.criterios]]`, cobrindo os componentes do protocolo e os de código do
  pipeline vigente (engine de derivação e adaptador por base) e as arestas de construção,
  conferência e manuais; verificar que `documentos gramatica` exibe o grupo e que a rubrica
  valida contra o protocolo.
- [ ] 1.2 Declarar o esquema de `docs/avaliacao.toml` em `src/rsl/gramatica.py`, com campo,
  tipo e exigência, inclusive `fonte` do componente (`protocolo`, `codigo`, `artefato`) e os
  campos da aresta; verificar que `documentos gramatica` mostra o grupo e que campo ausente ou
  desconhecido termina com PROTOCOLO_ILEGIVEL.
- [ ] 1.3 Validar a rubrica e o grafo contra o projeto (componente no vocabulário declarado,
  `check` no registro, peso positivo, faixas ordenadas, grafo acíclico, componente de código
  com módulo existente); verificar que cada defeito injetado reprova com REPROVADO e nomeia o
  elemento.
- [ ] 1.4 Acrescentar ao autoteste os casos de esquema e de validação da rubrica; verificar
  que cada caso falha com a verificação desligada e reprova com o código esperado quando
  ligada.
- [ ] 1.5 Provar a aresta do engine/adaptador: injetar `STR3` defasada e exigir REPROVADO em
  `documentos conferir`; declarar a aresta `ENG -> PROC` sem verificação que a imponha e
  exigir REPROVADO nomeando a aresta; verificar que `projeto impacto ENG` lista os
  procedimentos.
- [ ] 1.6 Cobrir a estrutura do pipeline: verificar que os componentes `FCT`, `CT`, `STR`,
  `ENG`, `ADP` e `PROC` estão no grafo, que a aresta que falta reprova e que o panorama usa o
  mesmo grafo.

## 2. Registro de verificações e dossiê

- [ ] 2.1 Criar o registro de verificações que associa id a cada conferência e métrica já
  existente, sem reimplementar cálculo; verificar que todo id da rubrica resolve e que id
  desconhecido reprova.
- [ ] 2.2 Implementar `projeto avaliar` na forma simples (índice global, tabela por seção,
  achados prioritários e o que não foi medido); verificar que a saída não grava arquivo e que
  os códigos de saída seguem a tabela do projeto.
- [ ] 2.3 Implementar `--detalhado`, com critério, estado, evidência, métricas e impacto na
  cascata por seção; verificar que cada critério exibe a evidência que o sustenta.
- [ ] 2.4 Implementar `--json` e `--secao ID`; verificar que o JSON contém seções, critérios,
  métricas e achados e que o filtro restringe a exibição sem alterar o índice.
- [ ] 2.5 Implementar índice, cobertura, `sem dado` e `não aplicável`, com a etapa corrente
  impressa; verificar que ausência de execução não eleva o índice e que seção sem critério
  determinado sai como `não avaliada`.
- [ ] 2.6 Implementar o bloco de métricas de qualidade (aderência, fidelidade, sensibilidade,
  cobertura de campo e as demais da tabela de índices) com valor, limiar, origem e data;
  verificar que métrica sem medição sai como `não medido` e que métrica sem limiar não entra
  no índice.
- [ ] 2.7 Implementar os achados `A01…` com componente, evidência, classe de conserto e
  dependentes; verificar que `data/pendencias.json` permanece inalterado e que a prioridade é
  declarada como proposta.
- [ ] 2.8 Acrescentar ao autoteste os casos de índice, cobertura, `sem dado`, achados e
  métricas; verificar que cada caso reprova o defeito injetado.
- [ ] 2.9 Registrar as métricas de estado que o panorama lê (aderência, fidelidade,
  sensibilidade com amostra e classificados, cobertura de campo, coerência entre expressões e
  as contagens da busca); verificar que cada uma resolve e que a ausência sai como
  `não medido`.
- [ ] 2.10 Implementar a função única de inferência de etapa e próximo passo, usada por
  `avaliar` e `panorama`; verificar que os dois não discordam quando leem os mesmos artefatos.

## 3. Cascata

- [ ] 3.1 Implementar `projeto impacto COMPONENTE` com fecho transitivo em ordem topológica,
  tipo de aresta e ação; verificar a cadeia `FCT3 -> CT3 -> STR3 -> ENG -> PROC` e que
  componente desconhecido termina com USO.
- [ ] 3.2 Implementar `projeto cascata` mapeando as verificações existentes sobre as arestas;
  verificar que `construcao` reprova a defasagem, `conferencia` sai `sem dado` quando não há
  medição, `manual` é declarada não detectável e componente de código sai como `prova no
  autoteste, não executada`.
- [ ] 3.3 Provar a aresta de construção no autoteste: injetar `STR3` defasada e exigir
  REPROVADO; declarar aresta de construção sem verificação que a imponha e exigir REPROVADO
  nomeando a aresta.
- [ ] 3.4 Acrescentar ao autoteste os casos de ciclo, componente inexistente, tipo inválido e
  ordem topológica; verificar que cada caso falha com a verificação desligada.
- [ ] 3.5 Verificar que `projeto panorama --mapa` deriva do mesmo grafo e que, sem
  `docs/avaliacao.toml`, o mapa mínimo não inventa arestas.

## 4. Panorama e visão geral

- [ ] 4.1 Implementar `projeto panorama` na forma padrão: etapa inferida com evidência,
  artefatos presentes e ausentes, execuções, métricas medidas e não medidas, pendências e
  próximo passo; verificar que não grava arquivo e que a saída não depende de outra
  conferência.
- [ ] 4.2 Implementar `--mapa`, `--etapas`, `--fluxo` e `--json` como views do mesmo estado;
  verificar que cada view mostra o recorte declarado e que nenhuma recalcula de forma
  divergente.
- [ ] 4.3 Implementar a degradação: artefato ausente ou ilegível vira `ausente`/`ilegível`; só
  configuração inválida e protocolo ilegível são fatais; verificar com estado mínimo e com
  exportação ausente.
- [ ] 4.4 Implementar a distinção entre pendências dos artefatos e pendências registradas, com
  os `PDnn`; verificar que `data/pendencias.json` permanece inalterado.
- [ ] 4.5 Implementar o próximo passo proposto, marcado como sugestão; verificar que etapa
  indeterminada lista alternativas e não escolhe.
- [ ] 4.6 Implementar a cobertura estrutural: lista de artefatos derivada das chaves de
  `[documentos]`, `[dados]`, `[analise]` e `[saidas]`, com templates expandidos; verificar que
  chave nova aparece ou reprova.
- [ ] 4.7 Acrescentar ao autoteste os casos do panorama: estado mínimo, todos os artefatos,
  cada view, sem escrita, sem rede, sem subprocesso e JSON; verificar que cada caso falha com
  a regra desligada.
- [ ] 4.8 Verificar que `panorama` e `avaliar` usam a mesma função de etapa, e que `panorama`
  e `cascata` usam o mesmo grafo e o mesmo registro de verificações, sem resultado divergente.

## 5. Interface, documentação e skills

- [ ] 5.1 Registrar `projeto panorama`, `projeto avaliar`, `projeto impacto` e `projeto
  cascata` em `src/rsl/__main__.py`, com a descrição do grupo `projeto` como "visão geral,
  avaliação, cascata, autoteste e pendências"; verificar que a ajuda do grupo `projeto` lista
  os quatro e que a ajuda de cada comando mostra as opções.
- [ ] 5.2 Atualizar `README.md`: `projeto panorama` na primeira leitura, o mapa com
  `docs/avaliacao.toml`, a nota de precedência sobre o grafo e a diretriz de visão geral em
  comando único; verificar que o caminho aparece uma vez e que a seção de precedência remete
  ao arquivo.
- [ ] 5.3 Atualizar `docs/procedimentos.md`: primeira leitura com `projeto panorama`,
  conferências transversais e passo de `registrar-decisao`; regenerar o bloco do catálogo no
  guia; verificar que `catalogo gerar` sai OK e que nenhum comando novo fica sem citação.
- [ ] 5.4 Atualizar a skill `revisar-projeto` para começar pelo panorama, ler o dossiê e
  responder os critérios manuais; verificar que ela cita os comandos e que `catalogo gerar`
  continua OK.
- [ ] 5.5 Atualizar a skill `registrar-decisao` para consultar `projeto impacto` antes de
  registrar emenda; verificar a citação e a passagem do catálogo.
- [ ] 5.6 Rodar a verificação de integração: `projeto autoteste`, `documentos conferir`,
  `dados conferir`, `catalogo gerar`, `projeto panorama` e `projeto avaliar`; verificar os
  códigos e relatar o que não foi medido.

## Workflow follow-up

- Arquivar a change depois que as verificações acima passarem e o pesquisador aprovar a
  rubrica inicial e as views do panorama.
