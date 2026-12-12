# Proposta

## Why

A leitura local hoje é escolha de cada comando (`--copia`) e vale só para as sementes; as
cópias de execução exigem o Zotero e saem com FONTE_EXTERNA sem ele. Nenhuma cópia diz se está
obsoleta: o instantâneo das sementes é lido sem conferência.

## What Changes

- Chave `[temporarios] usar_cache` (booleano, padrão falso) no `config.toml`. Verdadeira,
  todo comando lê sementes, cópias de execução e metadados da pasta `[temporarios] pasta`, como
  se `--copia` fosse dado. Falsa, o comportamento atual não muda.
- Obsolescência pela versão da biblioteca: no modo cache, se o Zotero responde, a cópia é
  conferida pelo marcador (versão da biblioteca e de cada item); a divergente ou ausente é
  baixada de novo antes do cálculo, e nunca se calcula sobre cópia sabidamente obsoleta. Sem
  resposta do Zotero, a cópia presente é usada e relatada como não verificada.
- `--copia` continua leitura offline, sem conferência.
- A resposta da OpenAlex e do Crossref ganha data da consulta, sem obsolescência: lida do cache
  primeiro, nos dois modos, como hoje.
- Ponto único de acesso aos três caches (sementes, cópias de execução, metadados): um módulo
  resolve local e modo; nenhum outro lê os caminhos de `[temporarios]`.
- O autoteste lê os sintéticos da change 16 por esse mesmo ponto, no modo cache.
- `projeto mostrar` lista as cópias usadas sem verificação.

## Capabilities

### New Capabilities
- `cache-local`: modo de leitura local, conferência de obsolescência e relato.

### Modified Capabilities
- `acesso-ao-zotero`: a conferência das cópias de execução cede ao modo cache.
- `metadados-das-sementes`: a leitura das sementes cede ao modo cache.

## Fora de escopo

- Nova chave de diretório: a pasta continua `[temporarios] pasta`.
- Obsolescência dos metadados por versão (OpenAlex e Crossref não têm versão de biblioteca).
- A geração dos dados sintéticos (change 16).
- O registro das execuções: é fonte versionada, não cache; o ponto único de leitura dele é o
  `Registro` da change 14.

## Impact

Pré-condição: changes 14 e 16 arquivadas. `contexto.py`, `busca/copias.py`,
`busca/registro.py`, `integracoes/zotero/copia.py`, `integracoes/metadados.py`,
`config.toml`, panorama; grupos `zotero`, `busca`, `sementes`, `configuracao`, `avaliacao`.
