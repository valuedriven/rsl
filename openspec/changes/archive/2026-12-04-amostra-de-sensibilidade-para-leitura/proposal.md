# Proposal

## Why

Para classificar a amostra da sonda, o pesquisador precisa ler o título, as palavras-chave e
o resumo de cada registro. Hoje o arquivo `analise/sensibilidade_<base>.toml` traz só título,
ano e DOI, abre cada entrada pela `chave` calculada e põe `elegivel` no meio dos campos. A
leitura obriga a alternar com `tmp/leitura_sensibilidade_<base>.md`.

O resumo da WoS e da Scopus é conteúdo licenciado e não pode ir ao repositório, que tem
remoto (decisão do pesquisador, 2026-11-29). Por isso, o resumo entra no arquivo só como
apoio de leitura, sai de cada entrada quando ela é classificada, e o commit fica recusado
enquanto algum resumo estiver no arquivo (decisão do pesquisador, 2026-12-04).

## What Changes

- Entrada de `[[amostra]]` na ordem `doi`, `titulo`, `ano`, `palavras_chave`, `resumo`,
  `facetas`, `nota`, `elegivel`. O campo `chave` sai do arquivo: a chave se calcula na leitura
  pela regra da deduplicação (DOI, ou título sem DOI). **BREAKING** para os arquivos atuais.
- `elegivel` passa a aceitar vazio, `yes` ou `no`. **BREAKING**: `sim`/`não` saem com DADOS.
- Entrada classificada (`elegivel` preenchido) com `resumo` sai com DADOS nos comandos que
  leem a amostra. A regravação só escreve `resumo` nas entradas sem `elegivel`.
- `dados conferir --indice` reprova o arquivo de sensibilidade que está no índice do git com
  algum `resumo`. O gancho versionado `.githooks/pre-commit` a executa.
- Migração única dos quatro arquivos atuais. A Scopus tem a amostra inteira classificada:
  `sim`/`não` viram `yes`/`no`, sem mudar nenhum juízo, sem `chave` e sem `resumo`.

**Fora de escopo:** mudar a seleção da amostra (a amostragem sistemática com início fixo
diante da "amostra aleatória documentada" do protocolo é pendência separada); a visão de
leitura em `tmp/`, que continua como está; versionar o arquivo antes da classificação.

## Capabilities

### New Capabilities

- Nenhuma.

### Modified Capabilities

- `analise-da-sensibilidade`: forma do arquivo, domínio de `elegivel`, resumo removido ao
  classificar e versionamento que recusa o resumo.

## Impact

`busca/sensibilidade.py` (gravação, leitura, `VALORES_ELEGIVEL`, `elegivel_de`, preservação),
`busca/indicadores.py`, `busca/simulacao.py`, `dados.py` (`--indice`), `__main__.py`,
autotestes, `.githooks/pre-commit` (novo), `analise/sensibilidade_*.toml` (migrados), skill
`avaliar-busca`, `docs/procedimentos.md`, `docs/glossario.toml` e `README.md` (ativação do
gancho).
