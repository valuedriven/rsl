# Proposta

## Why

`documentos validar` e `termos validar` divergem sobre a classificação: 106 relatos contra
"Nada pendente". A maior parte é de termo já aceito pelo ReT, sem recomendação de linha, e não
há como resolver esses relatos. E nenhum relato diz o que fazer.

## What Changes

- Termo com aceite do ReT e sem recomendação de linha deixa de ser relatado.
- `documentos validar` e `termos validar` relatam a classificação pela mesma regra.
- Cada bloco de relatos e de problemas termina com orientação: arquivo e comando.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `validacao-terminologica`, `leitura-do-protocolo`.

## Fora de escopo

- Sincronia das listas da `estrategia.toml` e exclusão de exceções órfãs: passam à
  reestruturação da gestão de termos (`termos.toml`), change própria.
- Troca da regra de flexão por biblioteca (medida e não recomendada).
- Renomeação `busca` → `base` (change `refatoracao-terminologica`).
- Reprovação nova na classificação.
