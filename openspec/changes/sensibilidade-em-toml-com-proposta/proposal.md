# Proposal

## Why

O arquivo de sensibilidade de cada base (`analise/sensibilidade_<base>.csv`) é onde o
pesquisador classifica a amostra da perda, mas é um CSV com toda a perda: na Scopus, 949
linhas, das quais só as 53 da amostra se classificam. O pesquisador edita uma planilha com
separador `;`, sem o resumo e sem as palavras-chave, e precisa filtrar a marca de amostra
para achar o que classificar. A classificação também fica sem ordem que ajude a leitura.

Avaliou-se automatizar uma proposta de classificação. Na amostra já classificada da Scopus
(53 registros: 30 elegíveis, 23 não), os critérios mecânicos (tipo documental excluído,
revisão sistemática no título) sinalizam 1 dos 23 não elegíveis, porque ano, idioma e tipo
documental já são filtro da consulta. A semelhança lexical com as sementes ordena melhor
(AUC 0,71, medida nessa amostra; estimativa sobre caso pequeno, de uma só base). Decisão do
pesquisador: usar a semelhança **só como ordem de leitura**, sem marca de "provável", e
deixar a classificação inteiramente com ele.

## What Changes

- **BREAKING** `[analise] sensibilidade` passa a `sensibilidade_{base}.toml`: uma tabela
  `[[amostra]]` por registro da amostra, com `chave`, `elegivel`, `nota` (do pesquisador) e a
  parte calculada curta (título, ano, DOI). A perda inteira deixa de ir ao arquivo versionado.
- **Ordem de leitura**: as entradas da amostra são gravadas da mais semelhante às sementes
  para a menos semelhante (título, resumo e palavras-chave). A ordem não muda quais registros
  estão na amostra: a seleção continua sistemática.
- **Visão de leitura em `tmp/`**: `[saidas] leitura_sensibilidade`
  (`leitura_sensibilidade_<base>.md`), regerável e fora do controle de versão, com título,
  ano, DOI, palavras-chave e resumo de cada registro, na mesma ordem. O resumo não vai ao
  arquivo versionado (decisão do pesquisador: o resumo de Scopus e WoS é conteúdo licenciado).
- **Perda completa em `tmp/`**: `[saidas] perda` (`perda_<base>.csv`), regerável.
- **Classificação fora da amostra preservada**: chave classificada que continua na perda mas
  sai da amostra nova vai a `[[fora_da_amostra]]`, sem contar na fração; chave que sai da
  perda continua relatada e descartada, como hoje.
- **Concordância relatada**: com a amostra inteira classificada, `conferencia sensibilidade`
  relata a concordância entre a ordem de leitura e a classificação, declarada como medida do
  sinal e não de elegibilidade.
- **Migração**: as classificações atuais (53 da Scopus) passam ao TOML; os CSV saem.

O que a change **não** faz:

- não preenche `elegivel` nem propõe valor para ele;
- não muda a regra de seleção da amostra, o tamanho-alvo nem a regra de decisão da faixa;
- não muda `conferencia simular`, além de ler o TOML.

Depende de `caminhos-e-nomes-dos-artefatos` (cenários de `Convenção de nomes`).

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `analise-da-sensibilidade`: arquivo TOML só com a amostra; ordem de leitura por semelhança;
  visão de leitura e perda completa em temporários; classificação fora da amostra
  preservada; concordância relatada.
- `interface-de-comando`: nome do arquivo de sensibilidade e das duas saídas novas.
- `derivacao-das-expressoes`: o cenário de saídas preservadas passa a nomear o TOML.

## Impact

- `src/rsl/busca/sensibilidade.py`, `src/rsl/busca/simulacao.py`, `src/rsl/config.py`
  (saídas novas), autoteste da sensibilidade, `config.toml`.
- `analise/sensibilidade_scopus.csv` e `analise/sensibilidade_wos.csv` → `.toml`.
- Skill `avaliar-resultados-da-busca`; README.
- Lê a cópia das sementes (`[dados] zotero`), já usada por outros subcomandos; sem rede.
