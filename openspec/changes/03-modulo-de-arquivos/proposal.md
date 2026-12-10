# Proposta

## Why

A entrada e a saída de arquivo estão em módulos rasos (`toml_texto`, `toml_edicao`,
`le_toml` de `memo`) e no meio de `geracao.py` (`grava_atomico`, com 7 importadores). `RAIZ`
é usado direto em 18 módulos, e `achados.py` recarrega o `config.toml` dentro de um
formatador; leituras TOML contornam o cache.

## What Changes

- Um módulo de arquivos: leitura TOML em cache, escrita atômica e edição TOML no lugar.
- Todo caminho vem da `Configuracao`; `RAIZ` deixa de ser importado fora dela.
- Os módulos rasos são absorvidos.

Refatoração sem efeito sobre comportamento.

## Fora de escopo

- Mudar chaves ou caminhos do `config.toml`.
- Cópia local do Zotero (01).
