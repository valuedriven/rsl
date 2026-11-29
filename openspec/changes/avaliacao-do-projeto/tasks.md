# Tasks

## 1. Fonte e gramática

- [ ] 1.1 Acrescentar `[documentos] avaliacao` ao esquema e ao `config.toml` (verificar com `configuracao mostrar` e com a reprovação de arquivo ausente de `documentos conferir`) e criar `docs/avaliacao.toml` com `versao`, `[faixas]`, `[[componentes]]`, `[[arestas]]`,
  `[[secoes]]` e `[[secoes.criterios]]`, cobrindo os componentes do protocolo e as arestas de
  construção, conferência e manuais; verificar que `documentos gramatica` exibe o grupo e que
  a rubrica valida contra o protocolo.
- [ ] 1.2 Declarar o esquema de `docs/avaliacao.toml` em `src/rsl/gramatica.py`, com campo,
  tipo e exigência; verificar que `documentos gramatica` mostra o grupo e que campo ausente ou
  desconhecido termina com PROTOCOLO_ILEGIVEL.
- [ ] 1.3 Validar a rubrica e o grafo contra o projeto (componente no protocolo, `check` no
  registro, peso positivo, faixas ordenadas, grafo acíclico); verificar que cada defeito
  injetado reprova com REPROVADO e nomeia o elemento.
- [ ] 1.4 Acrescentar ao autoteste os casos de esquema e de validação da rubrica; verificar
  que cada caso falha com a verificação desligada e reprova com o código esperado quando
  ligada.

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
  cobertura de campo) com valor, limiar, origem e data; verificar que métrica sem medição sai
  como `não medido` e que métrica sem limiar não entra no índice.
- [ ] 2.7 Implementar os achados `A01…` com componente, evidência, classe de conserto e
  dependentes; verificar que `data/pendencias.json` permanece inalterado e que a prioridade é
  declarada como proposta.
- [ ] 2.8 Acrescentar ao autoteste os casos de índice, cobertura, `sem dado`, achados e
  métricas; verificar que cada caso reprova o defeito injetado.

## 3. Cascata

- [ ] 3.1 Implementar `projeto impacto COMPONENTE` com fecho transitivo em ordem topológica,
  tipo de aresta e ação; verificar a cadeia `FCT3 -> CT3 -> STR3 -> EB* -> PROC` e que
  componente desconhecido termina com USO.
- [ ] 3.2 Implementar `projeto cascata` mapeando as verificações existentes sobre as arestas;
  verificar que `construcao` reprova a defasagem, `conferencia` sai `sem dado` quando não há
  medição e `manual` é declarada não detectável.
- [ ] 3.3 Provar a aresta de construção no autoteste: injetar `STR3` defasada e exigir
  REPROVADO; declarar aresta de construção sem verificação que a imponha e exigir REPROVADO
  nomeando a aresta.
- [ ] 3.4 Acrescentar ao autoteste os casos de ciclo, componente inexistente, tipo inválido e
  ordem topológica; verificar que cada caso falha com a verificação desligada.

## 4. Interface, documentação e skills

- [ ] 4.1 Registrar `projeto avaliar`, `projeto impacto` e `projeto cascata` em
  `src/rsl/__main__.py`; verificar que a ajuda do grupo e a ajuda de cada comando mostram as
  opções e que a saída sem subcomando lista os três.
- [ ] 4.2 Atualizar `README.md` (mapa com `docs/avaliacao.toml` e nota de precedência sobre o
  grafo); verificar que o caminho aparece uma vez e que a seção de precedência remete ao
  arquivo.
- [ ] 4.3 Atualizar `docs/procedimentos.md` (conferências transversais e passo de
  `registrar-decisao`) e regenerar o bloco do catálogo no guia; verificar que
  `catalogo gerar` sai OK e que nenhum comando novo fica sem citação.
- [ ] 4.4 Atualizar a skill `revisar-projeto` para ler o dossiê e responder os critérios
  manuais; verificar que ela cita os comandos e que `catalogo gerar` continua OK.
- [ ] 4.5 Atualizar a skill `registrar-decisao` para consultar `projeto impacto` antes de
  registrar emenda; verificar a citação e a passagem do catálogo.
- [ ] 4.6 Rodar a verificação de integração: `projeto autoteste`, `documentos conferir`,
  `dados conferir`, `catalogo gerar` e `projeto avaliar`; verificar os códigos e relatar o que
  não foi medido.

## Workflow follow-up

- Arquivar a change depois que as verificações acima passarem e o pesquisador aprovar a
  rubrica inicial.
