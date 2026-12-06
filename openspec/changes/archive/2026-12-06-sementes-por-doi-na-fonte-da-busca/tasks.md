# Tarefas

## 1. Leitura e geração

- [x] 1.1 Em `src/rsl/fonte.py` (validação de `[[sementes]]`, hoje por `id`) e na gramática: `[[sementes]]` com `doi` e `observacao`; reprovações da spec, nomeando o DOI; DOI normalizado como no casamento com o Zotero.
- [x] 1.2 Marcador `{semente:DOI}` nos campos de `[prosa]`: validação (DOI da base; `SE` seguido de número por extenso reprova) e substituição pelo `id` vigente em `src/rsl/procedimentos.py` (§5 e prosa). Ajustar o esqueleto de fonte nova (`procedimentos.py`, que hoje escreve `id`).

## 2. Migração das fontes

- [x] 2.1 ERIC: tirar a tabela da antiga SE8 (Nan Cenka 2023, retirada). BRAPCI: tabela da antiga SE5 pelo DOI `10.5433/1981-8920.2018v23n1p271` e `notas_sementes` com marcador. WoS: tabela da antiga SE10 pelo DOI `10.5771/9783956507762-484` e `notas_sementes` com marcador.
- [x] 2.2 `python3 -m rsl busca gerar` sem base e sem `--gravar`: conferir que a observação de Khoo cai na SE8 da WoS e a de Sousa na SE4 da BRAPCI. A gravação é do pesquisador.

## 3. Autoteste e documentação

- [x] 3.1 Em `src/rsl/autoteste/`: renumeração numa cópia e cada defeito injetado da spec; cada caso novo falha com a regra desligada. `python3 -m rsl autoteste executar`: os 2015 casos executados passam (nenhuma falha); a saída é 6 PARCIAL porque 8 casos de dados alheios a esta mudança não são executados no estado corrente do projeto.
- [x] 3.2 Skill `definir-conjunto-semente` (retirada: rodar `busca gerar --gravar` sem base como último passo; a fonte cita pelo DOI), skill `adaptar-base` e `docs/procedimentos.md` onde descrevem `[[sementes]]` da fonte; `catalogo gerar` sem divergência.
