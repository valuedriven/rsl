# Tasks

## 1. Código

- [ ] 1.1 Em `src/rsl/busca/sensibilidade.py`, inverter `titulo` e `ano` em `CAMPOS` e gravar
  cada faceta em sua própria linha como chave pontuada (`facetas.FCTn = true`), mantendo
  `facetas = {}` quando a tabela é vazia. Verificar: o arquivo gerado traz `ano` antes de
  `titulo` e uma linha por faceta, sem tabela inline.
- [ ] 1.2 Pré-preencher `facetas` das entradas sem `elegivel`, sem `facetas` e sem `nota` com
  `true` nas facetas reconhecidas por `facetas_atingidas` no título, nas palavras-chave e no
  resumo; deixar ausentes as demais; preservar `facetas` não vazia. Verificar: no caso de
  autoteste, a entrada com termo da faceta traz só `true` e a entrada sem termo traz `{}`.
- [ ] 1.3 Atualizar o cabeçalho de `sensibilidade.py` e o comentário de `[analise]
  sensibilidade` em `config.toml`: a ordem dos campos, a sugestão e a regra de que ela não
  fecha a classificação.

## 2. Autoteste

- [ ] 2.1 Em `src/rsl/autoteste/busca.py`, trocar o caso "entrada nova é gravada com
  `facetas = {}`" pela prova da sugestão: só `true`, facetas ausentes quando não
  reconhecidas, uma linha por faceta e `ano` antes de `titulo`. Verificar: o grupo da
  sensibilidade passa e o caso reprova se a sugestão preencher `false`.
- [ ] 2.2 Provar que `facetas` não vazia é preservada e que a sugestão não se aplica a
  entrada com `elegivel` ou `nota`. Verificar: a regravação byte a byte continua passando.

## 3. Documentação

- [ ] 3.1 Atualizar `README.md` (linha de `analise/sensibilidade_<base>.toml`), a skill
  `avaliar-busca`, `docs/glossario.toml` e `docs/procedimentos.md` onde mandam preencher
  `facetas` do zero, e corrigir a frase do README que ainda diz que o `resumo` só fica na
  entrada sem `elegivel`.
- [ ] 3.2 Verificar com `grep -rn "o .resumo. só fica\|preencha elegivel e facetas" README.md
  docs .agents` que a redação antiga não aparece.

## 4. Migração e verificação

- [ ] 4.1 Rodar `python3 -m rsl conferencia sensibilidade brapci`, `eric`, `scopus` e `wos`
  e conferir que as entradas sem classificação trouxeram a sugestão, uma faceta por linha, e
  `ano` antes de `titulo`. Verificar: `git diff -- analise/sensibilidade_*.toml` só muda a
  ordem dos campos e acrescenta as linhas de faceta.
- [ ] 4.2 Rodar `python3 -m rsl dados conferir`, `python3 -m rsl projeto autoteste` e
  `openspec validate facetas-sugeridas-da-sensibilidade --strict`. Verificar: `dados conferir`
  OK e autoteste sem falha; registrar no resultado o código PARCIAL por casos não executados,
  se ocorrer.
