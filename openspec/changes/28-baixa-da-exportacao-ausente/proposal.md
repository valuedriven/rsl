## Why

`indicadores medir --recuperacao` relata como defasagem a exportação ausente do cache sem
baixá-la do Zotero, embora confira com ele as presentes: a leitura descarta as ausentes antes
da conferência. As specs se contradizem sobre esse caso.

## What Changes

- Nos comandos que conferem as cópias de execução (os que aceitam `--rebaixar`), a exportação
  ausente é baixada antes da leitura e do relato.
- Ausente com o Zotero sem resposta: defasagem registrada, nunca DADOS nem FONTE_EXTERNA; sem
  novo pedido depois da primeira falha.
- O comando corretor nomeia base, expressão e execução.

## Fora de escopo

- Comandos que não conferem (`corpus deduplicar`, `complementar`, `filtrar`, `contar`,
  `projeto mostrar`, `projeto avaliar`).
- Cópia presente sem resposta do Zotero; instantâneo das sementes.

## Capabilities

### New Capabilities

### Modified Capabilities
- `vigencia-das-execucoes`: só a exportação não obtida é defasagem.
- `registro-das-execucoes`: leitura sem cache e sem Zotero deixa de ser DADOS.
- `cache-local`: cópia de execução ausente sem Zotero deixa de ser DADOS.
- `relatorio-de-indicadores`: "não medido" só para a exportação não obtida.

## Impact

`src/rsl/busca/registro.py`, `src/rsl/busca/copias.py`, autoteste (`busca`, `indicadores`),
`README.md`, skill `avaliar-busca`.
