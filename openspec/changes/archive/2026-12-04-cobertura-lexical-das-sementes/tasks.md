# Tasks

## 1. Cálculo e relato

- [x] 1.1 Calcular no ensaio as composições âncora a partir das facetas marcadas como âncora
  — cada uma sozinha e a conjunção de todas —, com numerador, denominador e proporção sobre
  todas as sementes; verificar com `python3 -m rsl aderencia ensaiar` sobre a cópia atual que
  as linhas das âncoras trazem as duas contas coerentes com a lista de sementes.
- [x] 1.2 Acrescentar ao bloco a variante "só título", a lista das sementes que falham em cada
  composição com marca de alinhamento, a contagem de sementes com campo ausente e a ressalva
  de que a medida não é a aderência de `aderencia medir` nem se compara ao limiar; verificar
  na saída do mesmo comando.
- [x] 1.3 Garantir que o comando continua sem criar nem alterar arquivo; verificar com o
  autoteste de `aderencia ensaiar` e com `git status --short` antes e depois da execução.

## 2. Ajuda e autoteste

- [x] 2.1 Atualizar a ajuda de `aderencia ensaiar` em `src/rsl/__main__.py` para nomear a
  cobertura lexical das sementes pelas facetas âncora e a distinção para a aderência;
  verificar com `python3 -m rsl aderencia ensaiar -h`.
- [x] 2.2 Cobrir no autoteste a âncora única, a conjunção, a semente que falha e entra no
  denominador, o termo só no resumo (três campos contra só título), a lista de falhas e a
  ausência de gravação; verificar com `python3 -m rsl projeto autoteste`.

## 3. Propagação do termo

- [x] 3.1 Atualizar `docs/procedimentos.md` — a sinopse de `aderencia ensaiar` no passo de
  teste de aderência — com o termo "cobertura lexical" e a distinção; verificar lendo o trecho
  e rodando `python3 -m rsl documentos conferir`.
- [x] 3.2 Atualizar `.agents/skills/definir-conjunto-semente/SKILL.md` §6 e
  `.agents/skills/avaliar-busca/SKILL.md` §1 para descrever o bloco e a distinção; verificar
  que as duas skills citam "cobertura lexical" e que `avaliar-busca` não a confunde com a
  aderência.
- [x] 3.3 Regenerar o bloco do catálogo em `docs/procedimentos.md` com
  `python3 -m rsl catalogo gerar --gravar` e conferir que a sinopse atualizada de
  `aderencia ensaiar` aparece sem reprovar.

## 4. Verificação de integração

- [x] 4.1 Rodar `python3 -m rsl documentos conferir`, `python3 -m rsl dados conferir`,
  `python3 -m rsl aderencia ensaiar` e `python3 -m rsl projeto autoteste`; verificar código 0
  nos quatro e que o ensaio imprime o bloco de cobertura lexical sem gravar arquivo.
- [x] 4.2 Conferir que os três deltas de spec e o `design.md` descrevem o comportamento
  implementado e que `openspec validate` aprova a change.

## Workflow follow-up

- Arquivar a change depois da verificação e da revisão do pesquisador.
- Conferir o resultado arquivado nas specs principais.
