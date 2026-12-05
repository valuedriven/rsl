## Why

O complemento por DOI (OpenAlex, Crossref) só alcança as sementes, e as análises leem cópias
locais que podem divergir do Zotero. O pesquisador decidiu que o Zotero é a fonte única dos
dados dos estudos.

## What Changes

- Novo `busca complementar`:
  - alvo por execução, coleção ou item;
  - campos por `--campos` ou `[metadados] campos`;
  - fonte externa só para campo vazio;
  - origem do complemento registrada no `Extra` do item.
- As análises conferem cada cópia local com o Zotero por um marcador de versão e só baixam
  a desatualizada; `--force` baixa tudo. A exportação da base é descartável.
- O complemento das sementes segue os mesmos campos e a mesma regra do campo vazio.

## Capabilities

### New Capabilities
- `complemento-dos-registros`

### Modified Capabilities
- `acesso-ao-zotero`: cópia conferida, marcador, `--force`.
- `registro-das-execucoes`: cache vindo do Zotero.
- `metadados-das-sementes`: cópia renovada; campos e campo vazio.
- `relatorio-de-indicadores`: obtém do Zotero e registra a versão lida.

## Impact

`metadados.py`, `zotero.py`, `busca/`, `config.toml`, autoteste, skills, `README.md`.

## Fora de escopo

- Sobrescrever campo já preenchido.
- Itens sem DOI.
- Outras fontes.
- Registro da decisão no histórico (pesquisador).
