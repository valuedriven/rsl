# Proposal

## Why

Quem recebe `REPROVADO` nem sempre fica sabendo o que fazer. `projeto validar --tudo` manda
"seguir a orientação da própria saída", mas `projeto avaliar` e `projeto validar
--dependencias` não trazem orientação, e vários outros comandos só descrevem o problema.

## What Changes

- Todo comando que termina REPROVADO imprime o bloco `AÇÕES CORRETIVAS` logo antes da linha do
  código; com `--json`, o campo `acoes`.
- `projeto avaliar` e `projeto validar --dependencias`: ação por achado e por aresta, distinta
  para medida defasada e medida fora do limiar.
- `projeto validar --tudo`: as ações de cada citação reprovada aparecem junto do seu
  `REPROVADO`, antes da saída integral.
- O autoteste reprova o comando que reprova sem ação.

Fora de escopo: executar a correção; mudar regra, limiar ou código de saída; os demais
códigos, que mantêm a orientação atual.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities
- `interface-de-comando`: bloco de ações em toda reprovação.
- `leitura-do-protocolo`: a orientação dos PROBLEMAS passa ao bloco de ações.
- `validacao-agregada`: ações junto do código de cada reprovação.
- `avaliacao-do-projeto`: ação por achado.
- `cascata-dos-artefatos`: ação por aresta reprovada.

## Impact

Código dos comandos, autoteste, README e skill `revisar-projeto`.
