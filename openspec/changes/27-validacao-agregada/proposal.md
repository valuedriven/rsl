# Proposal

## Why

A revisão (`revisar-projeto`, §2) roda à mão, uma a uma, as conferências do guia: a
esquecida passa despercebida, e não há relato único do que reprovou e de como consertar.

## What Changes

- `projeto validar --tudo`: roda em sequência, só em leitura, as linhas do guia marcadas para
  ele e relata o resultado, a tabela, cada reprovação com o conserto do guia e o que ficou fora. Termina com o código mais grave.
- `--sem-autoteste` pula o autoteste e, sem reprovação, termina PARCIAL.
- `termos validar --sem-consulta`: lista as células pendentes de idioma sem consultar os
  instrumentos; é a forma que o agregado executa.
- Nova coluna na tabela do guia classifica cada linha (`conferência`, `leitura`,
  `não — razão`). `projeto gerar --catalogo` reprova a classificação inválida, a linha
  executada com `--gravar` e a autoinclusão.

Fora de escopo: relatório em arquivo, paralelismo, critérios manuais do dossiê, `--gravar`,
fonte externa, mudança de regra existente.

## Capabilities

### New Capabilities
- `validacao-agregada`: execução agregada das conferências do guia e classificação das linhas.

### Modified Capabilities
- `interface-de-comando`: PARCIAL cobre a validação agregada com conferência não executada.
- `validacao-terminologica`: `termos validar --sem-consulta`, sem requisição.

## Impact

Código do comando, do catálogo e de `termos validar`; autoteste; guia; skill `revisar-projeto`;
README.
