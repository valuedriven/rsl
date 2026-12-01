# Proposal

## Why

A seção `[zotero]` nomeia as duas coleções de modos diferentes: as sementes por
`biblioteca` + `colecao` (chave), as buscas por `library` + `search_collection`, onde o
segundo valor era o NOME da coleção, procurada na raiz da biblioteca. O `config.toml` em uso
já traz `search_collection = "GSHTCVXN"`, que é a CHAVE da coleção `buscas`: o código
continuaria procurando uma coleção chamada `GSHTCVXN`, não a encontraria e sairia com DADOS.
Além disso, `library` é opcional e cai na biblioteca das sementes, que é outro grupo do
Zotero — um padrão que manda a busca para o grupo errado.

## What Changes

- Renomear as chaves: `biblioteca` → `seeds_library`, `colecao` → `seeds_collection`,
  `library` → `search_library`; `search_collection` mantém o nome e passa a ser a chave da
  coleção.
- **BREAKING**: as quatro chaves passam a ser obrigatórias; `search_library` deixa de cair na
  biblioteca das sementes e `search_collection` deixa de ser opcional.
- **BREAKING**: as coleções passam a ser endereçadas pela chave, sem procura por nome; some a
  localização da coleção das buscas na raiz por nome e, com ela, a recusa de homônimas na raiz.
- **BREAKING**: a biblioteca só vale na forma `groups/<id>` ou `users/<id>`; o endereço da
  biblioteca de grupo no site deixa de ser aceito. A coleção só vale na forma de chave do
  Zotero (oito caracteres maiúsculos), validada na carga.
- A chave antiga na configuração reprova com mensagem de renomeação (`RETIRADAS`), em vez de
  cair em "chave desconhecida".
- Quem precisa de uma coleção confere que o par biblioteca+chave existe antes de usar; par
  inexistente sai com DADOS nomeando os dois. Para a coleção das buscas, confere também que
  ela está na raiz.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `acesso-ao-zotero`: as chaves de configuração da biblioteca e das coleções, a forma aceita
  de cada uma, a obrigatoriedade das quatro, o fim do padrão da biblioteca e a conferência de
  existência da coleção antes do uso.

## Impact

- `config.toml`, `src/rsl/config.py`, `src/rsl/zotero.py`, `src/rsl/relatorio.py`.
- `src/rsl/autoteste/configuracao.py` e `src/rsl/autoteste/zotero.py`: trocam as chaves e os
  testes que descrevem o comportamento antigo (padrão da biblioteca, nome da coleção,
  endereço do site) passam a reprovar o novo.
- Leitura: `README.md`, `docs/procedimentos.md`, `openspec/specs/acesso-ao-zotero/spec.md`.
- Nenhuma dependência nova; nenhuma alteração nos dados do Zotero nem no formato da cópia.
