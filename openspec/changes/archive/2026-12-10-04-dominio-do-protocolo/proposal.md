# Proposta

## Why

Com o protocolo decomposto em TOML por entidade, a forma de cada arquivo mora em
`gramatica.py`, a construção da entidade em `protocolo_toml.py` e `leitura.py` e as regras em
outros módulos. Mudar um arquivo do protocolo toca três lugares. `gramatica.py` também guarda
a forma da pasta da base, da avaliação e do guia, que têm dono próprio.

## What Changes

- `src/rsl/dominio/`: uma entidade por arquivo do protocolo (questões e facetas, controle
  terminológico, expressões, critérios, revocação, fontes, procedimentos, instrumentos,
  sementes, termos), cada uma com esquema, leitura e regras juntos.
- Uma interface de carga do protocolo a partir da configuração.
- `gramatica mostrar` monta a ajuda a partir dos donos; `gramatica.py`, `leitura.py` e
  `protocolo_toml.py` se dissolvem. A forma da pasta da base vai para `adaptadores/`.
- Flexão, composição e DOI entram no domínio.
- Sai o leitor do protocolo em Markdown, sem uso desde a decomposição.

Refatoração sem efeito sobre comportamento: `gramatica mostrar` com saída idêntica.

## Fora de escopo

- Mudar a forma de qualquer arquivo do protocolo ou da pasta da base.

## Dependência

01 e 02 (arquivadas) e 03 (leitura TOML e gravação pelo pacote de arquivos).
