# Proposta

## Why

O catálogo do guia ficou defasado sem que o panorama, o dossiê ou `projeto atualizar` o
apontassem: só `projeto gerar --catalogo` reprovava. E o bloco gerado mora dentro de um arquivo
autoral, misturando saída de geração e texto escrito à mão.

## What Changes

- Pasta `guia/` na raiz, seção `[guia]` no `config.toml`, versionada e fechada, com cinco
  chaves: `fluxo` (módulos, etapas e passos; o atual `guia_execucao.md`, renomeado),
  `conferencias` (Conferências transversais), `indices` (Índices da localização dos
  estudos), `apoio` (Catálogo de apoio) e `catalogo` (índices por skill e por comando, gerado).
- **BREAKING**: a chave do guia sai de `[protocolo]`; remissões nas skills, no README e nas
  specs passam às chaves de `[guia]`.
- O catálogo vira arquivo inteiro gerado, sem marcadores.
- O catálogo defasado entra no panorama, no dossiê e em `projeto atualizar`, que o regenera
  com `--gravar`. O autoteste já prova que a conferência reprova o catálogo defasado; os casos
  novos provam esses três relatos.

## Capabilities

### New Capabilities

### Modified Capabilities
- `catalogo-de-apoio`: leitura dos arquivos de `[guia]`; catálogo em arquivo próprio; relato
  do defasado no estado do projeto.
- `organizacao-por-entidades`: quinta seção versionada, `[guia]`.
- `interface-de-comando`: o guia localizado pelas chaves de `[guia]`.

## Fora de escopo

- Conteúdo do guia: os textos se movem sem reescrita, salvo as remissões entre os arquivos.
- A rubrica e os critérios do dossiê além do relato do catálogo.

## Impact

`config.toml`, `src/rsl/config.py`, `catalogo.py`, `avaliacao/etapa.py`, panorama, dossiê e
`projeto atualizar`; gramática do guia; `docs/gestao/avaliacao.toml` (aresta do catálogo);
quatro skills, `README.md` e `docs/gestao/introducao.md`.
