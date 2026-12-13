## 1. Escolha por base no arquivo de termos

- [x] 1.1 `src/rsl/dominio/termos.py` (`T_TERMOS`): campos `reducao` (tabela base → motivo) e `subconjuntos` (tabela base → lista de ids), com tipo novo no `CampoFonte` se preciso (`dominio/esquema.py`, `TIPOS` e `aceita`). Pronto: `projeto mostrar --gramatica` os mostra.
- [x] 1.2 Conferência cruzada na leitura da base (`src/rsl/adaptadores/pasta.py`): sigla desconhecida, id de subconjunto não declarado na base, faceta diferente e motivo vazio reprovam com PROTOCOLO_ILEGIVEL, nomeando tabela, base e campo.
- [x] 1.3 Autoteste `--grupo gramatica` e `--grupo validacao`: os casos de 1.2, com o controle que reprova sem a conferência. Aprovados.
- [x] 1.4 Rodar o autoteste e commitar o bloco.

## 2. Forma radical derivada e subconjuntos montados do arquivo de termos

- [x] 2.1 `src/rsl/adaptadores/esquema.py`: `T_RADICAL` e `T_SUBCONJUNTOS` sem `termos`; `T_REDUCAO` e `T_FORMAS_DA_BASE` saem. Leitura em `adaptadores/pasta.py` (fim de `_le_listas`/`declaradas`).
- [x] 2.2 Derivação da forma radical (termos da STR não alcançados por outro, pelas classes de derivação, menos os reduzidos) e montagem dos subconjuntos a partir do arquivo de termos, onde hoje se leem as listas: `adaptadores/composicao.py`, `derivado.py`, `procedimento.py`, `cobertura.py` (`_radical_alcanca`).
- [x] 2.3 `src/rsl/sincronia.py`: sai a escrita na `estrategia.toml`; o ensaio de `buscas gerar` lista o que entra ou sai da forma radical e dos subconjuntos em relação ao procedimento gravado.
- [x] 2.4 Autoteste `--grupo geracao` e `--grupo procedimentos`: forma radical derivada, termo alcançado fora, reduzido fora, `termos` em `[[radical]]` reprova, seleção defasada com as duas saídas no arquivo de termos. Aprovados.
- [x] 2.5 Rodar o autoteste e commitar o bloco.

## 3. Documentação

- [x] 3.1 README (tabela de arquivos e fluxo de edição do quadro), skills `.agents/skills/adaptar-base/SKILL.md` e `.agents/skills/estabelecer-controle-terminologico/SKILL.md` (onde se declara redução e subconjunto; sem formas da base) e comentários das `estrategia.toml`.
- [x] 3.2 Rodar o autoteste e commitar o bloco.

## 4. Migração das bases (passo do pesquisador)

- [x] 4.1 Script descartável na pasta de rascunho: lê `[[reducao]]` e os `termos` de `[[subconjuntos]]` de cada base e grava `reducao` e `subconjuntos` nas tabelas do arquivo de termos (editor por bloco da change 19); retira as listas das `estrategia.toml`; ensaio de `buscas gerar` de todas as bases, com o diff da forma radical derivada contra a atual entregue ao pesquisador (Q2).
- [x] 4.2 Com a autorização do pesquisador: gravar, `buscas gerar --gravar`, e `buscas validar` e `protocolo validar` terminam com OK.
- [x] 4.3 Rodar o autoteste e commitar o bloco.

## 5. Correção da verificação

- [x] 5.1 Delta de `leitura-do-protocolo`: a orientação de termo fora da lista nomeia `[protocolo] termos` e as duas saídas (`subconjuntos` e `reducao` na tabela do termo).
- [x] 5.2 Delta de `adaptador-de-base`: "Adaptador não inventa termo" substituído por "Termo da base tem origem no quadro" (origem no quadro, na STR e no arquivo de termos), sem `[[reducao]]` nem `[[formas_da_base]]`; o cenário "Forma da base" sai.
- [x] 5.3 Delta de `gramatica-do-protocolo`: "Fonte do procedimento no contrato" sem `[[formas_da_base]]`; "Arquivo de termos no contrato" com `reducao` e `subconjuntos`.
- [x] 5.4 Deltas de `pasta-de-busca-por-base` (cenário "Distribuição das tabelas") e `fonte-do-procedimento` (cenário "Tabelas do esquema"): sem `[[reducao]]` no `estrategia.toml`.
- [x] 5.5 Deltas de `geracao-dos-procedimentos` (§3 "redução", "Termo reduzido") e `cobertura-por-base` ("Correspondência com a fonte"): leem `reducao` da tabela do termo em `[protocolo] termos`.
- [x] 5.6 Autoteste (grupo `validacao`): `termos validar --gravar` preserva `reducao` e `subconjuntos` no termo que fica e os retira com o termo que sai, com controle que reprova sem esses campos em `CAMPOS_TERMOS`.
- [x] 5.7 Rodar o autoteste e commitar o bloco.
