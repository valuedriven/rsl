# Proposta

## Why

Com o protocolo decomposto em TOML por entidade, a forma de cada arquivo mora em
`gramatica.py` (2224 linhas, 814 referências `G.X`), a construção da entidade em
`leitura.py` e as regras em outros módulos. Mudar um arquivo do protocolo toca três lugares.

## What Changes

- `src/rsl/dominio/`: uma entidade por arquivo do protocolo (questão e facetas, termo, expressão,
  critério, fonte, semente), cada uma com esquema, leitura e regras juntos.
- Uma interface de carga do protocolo a partir da configuração.
- `gramatica mostrar` monta a ajuda a partir das entidades; `gramatica.py` e `leitura.py`
  se dissolvem.
- Flexão, composição e DOI entram no domínio.

Refatoração sem efeito sobre comportamento: `gramatica mostrar` com saída idêntica.

## Fora de escopo

- Mudar a forma de qualquer arquivo do protocolo.
- Esquema do adaptador da base (02).

## Dependência

01 (tira o Zotero de `leitura.py`) e 02 (tira o esquema do adaptador da gramática).
