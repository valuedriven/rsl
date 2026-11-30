# Tasks

Depende de `strings-dos-tres-blocos`: a string genérica consome a STR visual com os três
blocos.

## 1. Contrato do adaptador na gramática e na fonte

- [x] 1.1 Acrescentar `[adaptador]` e o domínio de `[cobertura] derivacoes` (`morfologia`, `radical`, `singular`, `padrao`) à gramática e ao leitor da fonte; verificar com `python3 -m rsl documentos gramatica` que a tabela e o domínio aparecem.
- [x] 1.2 Acrescentar testes de capacidade desconhecida, capacidade ativa sem evidência e classe fora do domínio; verificar que `python3 -m rsl projeto autoteste` reprova cada cópia defeituosa e passa com a fonte válida.
- [x] 1.3 Declarar `[adaptador]` nas fontes `wos`, `scopus`, `eric` e `brapci`, com as capacidades e os estados medidos; na ERIC, declarar `vocabulario_controlado` e `stemming` como `nao_verificado`; verificar com `python3 -m rsl documentos conferir` que nenhuma base reprova por campo ausente.

## 2. Engine geral

- [x] 2.1 Implementar a detecção de padrão `N+ADJ`, `N+PREP+N` e `ADJ+N` e a geração de variantes marcadas, preservando a forma original; verificar com testes de `prática educacional`, `educational practice` e `ensino-aprendizagem` que as duas primeiras derivam e a terceira fica `indeterminado`.
- [x] 2.2 Implementar a ordenação determinística e a composição genérica das expressões, sem campo nem filtro; verificar que duas execuções com a mesma entrada produzem a mesma string e que a saída não contém `TS=`, `TITLE-ABS-KEY` ou `abstract:`.
- [x] 2.3 Acrescentar ao autoteste o caso de padrão desligado e o de sigla de base na saída; verificar que o autoteste falha quando a derivação ou a separação de base é desfeita.

## 3. Adaptador por base

- [x] 3.1 Implementar a seleção das classes de derivação por base e a recusa de classe não declarada; verificar com fontes de teste que usam só `padrao`, `morfologia` + `padrao` e nenhuma classe.
- [x] 3.2 Implementar a aplicação das capacidades declaradas — campo, frase, truncamento, número, vocabulário controlado, filtros, execução e partição — e a recusa de capacidade não declarada; verificar com o ensaio de `procedimentos gerar` em cada base.
- [x] 3.3 Garantir que o adaptador só usa termo da string genérica, de `[[reducao]]`, `[[subconjuntos]]`, `[[radical]]` ou `[[curadas]]`; verificar que termo inventado reprova a base no autoteste.
- [x] 3.4 Manter a ERIC com todos os termos livres enquanto `vocabulario_controlado` estiver `nao_verificado`; verificar nos blocos de busca do procedimento gerado que não aparece `descriptor:`.

## 4. Cobertura por classe

- [x] 4.1 Estender a cobertura para recalcular `singular` e `padrao` a partir da STR visual, além de `morfologia` e `radical`; verificar que a variante de padrão presente passa e a não declarada reprova.
- [x] 4.2 Acrescentar o relato de cobertura por faceta e classe; verificar que a saída de `documentos conferir` mostra os números de cada classe sem confundir cobertura com recall.

## 5. Geração dos procedimentos

- [x] 5.1 Ajustar `procedimentos gerar` para consumir a string genérica e as classes do adaptador, mostrando no ensaio a origem de cada variante e de cada forma; verificar que uma variante de padrão e uma forma de plural aparecem com origem.
- [x] 5.2 Atualizar `geracao-dos-procedimentos` e `cobertura-por-base` no código e nos testes para a nova origem; verificar que o procedimento gerado contém a STR por base e que a conferência de igualdade continua byte a byte.
- [x] 5.3 Rodar `python3 -m rsl procedimentos gerar` para todas as bases, revisar a diferença e confirmar que a ERIC não ativa as capacidades não verificadas.

## 6. Skills e documentos

- [x] 6.1 Atualizar `gerar-strings-de-busca`, `gerar-procedimento-de-busca`, `declarar-flexao-por-base` e `elaborar-expressoes-de-busca` para explicar engine, adaptador e classes; verificar com `grep` que as skills não mandam o pesquisador declarar padrão nem variante.
- [x] 6.2 Atualizar `README.md`, `docs/procedimentos.md` e o guia para a terminologia CT → STR visual → engine → adaptador → STR por base → procedimentos; verificar que a precedência e o mapa citam a nova etapa.

## 7. Integração

- [x] 7.1 Rodar `python3 -m rsl strings gerar`, `python3 -m rsl procedimentos gerar`, `python3 -m rsl documentos conferir` e `python3 -m rsl projeto autoteste` e confirmar que os quatro terminam em OK.
- [x] 7.2 Conferir que a mudança no CT produz diferença em `strings gerar` e em `procedimentos gerar`, e que `documentos conferir` reprova o procedimento defasado.
