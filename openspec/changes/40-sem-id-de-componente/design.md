# Design

## Context

O levantamento foi feito em 2026-12-22, só com leitura.

- **Gramática.** Todas as famílias usam a classe `Identificador` (`dominio/esquema.py`), com
  prefixo declarado:
  - `I_FCT`, `I_QER`, `I_STR`, `I_EB`, `I_CT` (QT), `I_BD`, `I_CE`, `I_SE`, `I_SD`;
  - `I_PROC` e `I_DEGRAU_P`, que compartilham o prefixo `P`;
  - `I_DEGRAU_R`, `I_FERR`, `I_INSTR` e `I_FOR`.
- **Fora da gramática:**
  - o prefixo da execução, `"EX"`, fixado em `busca/registro.py`;
  - o retorno de sondagem `R<k>`, que só existe na regex `_TOKEN_RELACAO` de
    `adaptadores/pasta.py`.
- **Guarda da change 39** (`autoteste/nomes_antigos.py`):
  - reprova `EB<dígito>` em `src/rsl` e, por `achados_de_id_em_textos`, em skills, specs,
    deltas ativos e `config.toml`;
  - não aplica a expressão aos requisitos que um delta substitui.
- **Ocorrências de id concreto:**
  - código de produção: só exemplos em ajuda e mensagem, docstrings e comentários; nenhum
    ramo de lógica depende de id;
  - prefixo fixado sem número: `_mesma_familia` e `rubrica.py` (conjunto de prefixos),
    `coerencia.py`, `termos/consistencia.py` e `interface.py` (metavars);
  - autoteste: cerca de 320 ids literais, dos quais 194 são EX;
  - specs principais: 622 ocorrências em 24 specs;
  - skills: 9.

## Goals / Non-Goals

**Goals:** garantir por construção que nenhum componente cite id concreto, e que todo id que
o código compõe saia do prefixo declarado.

**Non-Goals:**
- renomear prefixos além dos três de D7;
- migrar o registro das execuções (passo do pesquisador, D8);
- migrar notas no Zotero (fonte externa);
- retirar `STRX`, ver D6.

## Decisions

### D1. Guarda única por família, derivada da gramática
Uma única expressão reúne os prefixos de todos os `Identificador` e os de execução e de
retorno, na forma `\b(?:prefixos)\d`. Os prefixos mais longos vêm primeiro.

O achado nomeia a família, pelo rótulo do `Identificador`. Os alvos e o desconto por delta são
os da change 39; o autoteste (`src/rsl/autoteste`) entra como alvo, conforme a decisão do
pesquisador.

*Alternativa:* uma regex por família, escrita à mão. Foi descartada porque repete o prefixo,
contra "Fonte única da gramática".

### D2. `EX` e `R<k>` declarados como forma
- A execução ganha um `Identificador` (`I_EX`).
- `busca/registro.py` compõe o próximo id a partir dele.
- O retorno de sondagem ganha uma constante de forma na gramática das sondagens, e
  `_TOKEN_RELACAO` passa a derivar dela.

Com isso, a guarda, o código e o autoteste leem o mesmo prefixo.

### D3. Ids do autoteste montados pelo prefixo
O helper `ident_eb(n)` é generalizado como `ident(identificador, n)`. Toda fixture monta os ids
por ele ou os lê do protocolo da cópia. Nenhum literal com dígito fica no autoteste, nem em
nome de caso ou em comentário.

### D4. Cenários de spec pelo papel
O id de cada cenário dá lugar ao papel do componente: "o critério sem justificativa", "a
faceta de práticas", "a segunda sondagem da WoS", "o degrau de precisão de menor ordem".

Quando o THEN repete o id que o WHEN traz, o cenário diz "nomeando o id desse critério".
Quando a numeração é o próprio objeto do cenário (sequência de `SEn`), ele diz "a semente fora
de sequência e o id esperado".

A forma da família (`FCTn`) continua permitida.

Cada spec recebe um delta próprio:
- MODIFIED, que mantém o título de todos os cenários;
- REMOVED+ADDED, para cenário cujo título tenha id.

### D5. Docstrings e comentários contam
O id concreto em docstring ou comentário também reprova, como na change 39, porque o texto fica
errado se a numeração mudar.

Ajudas e mensagens que precisam mostrar exemplo usam a forma da família, composta como
`f"{I_FCT.prefixo}n"`.

### D6. `STRX` fica
`STRX` é id fixo por decisão de design: a exclusão. Ele não tem dígito, e por isso a guarda não
o pega.

As mensagens que hoje o escrevem literal passam a usar `ID_STR_EXCLUIDOS`. As specs e skills
podem citá-lo.

### D7. Prefixo único por família (decisão do pesquisador)
- Procedimento: `P` → `PRD` (`I_PROC`). O degrau de precisão continua `P`.
- Sondagem: `SD` → `SND` (`I_SD`). As citações de sondagem em forma minúscula (`BDn/sdn-data`)
  acompanham e viram `sndn`, se derivam do prefixo; se não derivam, passam a derivar.
- Retorno de consulta na relação: `R<k>` → `RET<k>` (D2). O degrau de revocação continua `R`.

Uma conferência da gramática exige prefixos distintos entre as famílias. Com os três
renomeados, a guarda (D1) lê cada prefixo sem ambiguidade.

*Alternativa:* manter a colisão e desambiguar pelo contexto. Foi descartada pelo pesquisador.

### D8. Migração dos dados junto com a forma
A forma e os dados mudam no mesmo bloco. Sem isso, o autoteste não roda, porque reprova o
documento corrente (lição da change 39).

O apply migra estes arquivos:
- `docs/protocolo/procedimentos.toml` (ids) e as referências a procedimento em
  `niveis_revocacao.toml` (`onde`), `glossario.toml` e nas `estrategia.toml`;
- `sondagens.toml`, `adaptador.toml` e `estrategia.toml` de cada base: ids, `depende_de`,
  citações e relações;
- os procedimentos e o protocolo legível, regenerados.

O executor distingue, em cada ocorrência de `P<n>` e `R<n>`, o degrau (fica) do procedimento ou
do retorno (muda), pelo campo em que a ocorrência aparece. Ocorrência em prosa que não se
resolve assim fica sem mudar e é relatada.

Selos calculados sobre texto que contém id são recalculados pela função do próprio código,
nunca à mão.

As citações de sondagem no `execucoes.toml` são passo do pesquisador: o apply ensaia a
migração numa cópia.

## Risks / Trade-offs

- **Notas e anexos no Zotero citam ids antigos**: ficam como histórico. A ligação continua pela
  data e pela base da citação.

- **Falso positivo com prefixos curtos** (`P`, `R`, `I`, `SE`, `CE`): o `\b` antes e o dígito
  depois evitam a maior parte. O que sobrar, como sigla de norma, aparece no autoteste e se
  reescreve.
- **Volume de deltas** (24 specs): os blocos são divididos por grupo de specs, e um bloco
  mecânico revisa a sincronização numa cópia.
- **Cenário menos concreto**: aceito pela decisão do pesquisador (pelo papel).

## Open Questions

Nenhuma. O "(P11)" de `gerar-strings-de-busca/SKILL.md` remete a um procedimento do
protocolo, o da busca por citação. A skill passa a citá-lo pelo papel: "o procedimento de busca
por citação do protocolo".
