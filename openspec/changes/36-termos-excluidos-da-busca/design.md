# Design

## Context

O quadro (`dominio/controle_terminologico.py`, `quadro`) produz `d["tabelas"]` por faceta; tudo
o que itera o quadro (termos, geração, consistência) parte dali. As STR gravadas exigem id
`STRn` casado com `FCTn` (`dominio/expressoes.py`, `F_STRING`); o parser da composição reprova
`NOT` (`grupos_de_composicao`); a avaliação local é `satisfaz_em` sobre facetas atingidas,
repetida em derivação, fidelidade, indicadores, sensibilidade e simulação. A consulta da base
é montada em `adaptadores/composicao.py` (`_texto`, `_particiona`).

## Goals / Non-Goals

**Goals:** exclusão declarada num ponto só, aplicada por construção a toda expressão, em toda
base e em toda avaliação local; seção vazia sem efeito.

**Non-Goals:** exclusão por faceta; sondar negação nas bases; escolher termos.

## Decisions

1. **Excluídos fora de `d["tabelas"]`.** O leitor devolve `d["excluidos"] = {idioma: [termos]}`
   à parte. Assim os laços de consulta, padronização, duplicata e idiomas os ignoram sem
   mudança; só a sincronização de `termos.toml` e a geração os leem. Alternativa rejeitada:
   pseudo-faceta em `tabelas`, que obrigaria filtrar em cada laço.
2. **`faceta = "excluidos"` no arquivo de termos**, com o subconjunto de campos de contagem.
   Mantém a invariante "uma tabela por termo" e dá lugar às exceções de flexão do termo.
3. **STRX como `[[strings]]` com `id = "STRX"` e `faceta = "excluidos"`**: `F_STRING` passa a
   admitir esse par. Geração e conferência reusam `esperada_str`/`diferencas` com a lista dos
   excluídos no lugar das linhas da faceta, sem subsunção.
4. **Exclusão implícita, nunca escrita na composição.** O parser continua reprovando `NOT`;
   a mensagem ganha o caso da STRX. Um único ponto (`exclusao_de(protocolo)`, em
   `dominio/expressoes.py`) diz se há exclusão e quais termos; derivação, composição e anatomia
   o consultam, em vez de cada uma decidir.
5. **Avaliação local num ponto só:** `vocabulario_da_base` inclui o grupo de exclusão sob a
   chave `excluidos`, então `facetas_atingidas` já o reconhece com o casamento das facetas; e
   `satisfaz_em` devolve falso quando `excluidos` está entre as atingidas. Os cinco chamadores
   (derivação, fidelidade, indicadores, sensibilidade, simulação) herdam a exclusão sem mudança
   própria; os que exibem facetas omitem a chave `excluidos`. Sem exclusão, a chave não existe.
6. **Adaptador:** categoria `negacao` em `CATEGORIAS` e capacidade `negacao` em `CAPACIDADES`;
   `[composicao] negacao = { operador, campo, forma }` na estratégia, com `operador ∈ {"AND
   NOT", "NOT", "-"}`. `_verifica_capacidades` só exige a negação quando há exclusão. `_texto`
   acrescenta o grupo negado depois das facetas e antes das cláusulas; `_particiona` o trata como
   parte fixa de cada consulta. Com `-`, cada termo recebe o prefixo e o grupo entra com `AND`.
7. **Anatomia:** o nível `X` usa `_transformada` com e sem exclusão; os níveis 3 e 4 passam a
   usar a forma sem exclusão. A ordem das causas segue a ordem dos níveis.

## Risks / Trade-offs

- A exclusão pode retirar sementes. O indício na recuperação e a causa `exclusão` na anatomia
  tornam isso visível; a decisão de rever os termos fica com o pesquisador.
- Hoje só a Scopus tem negação oficial: com termo excluído, ERIC, WoS e Brapci reprovam até
  serem sondadas. Isso foi decidido assim.
- A precedência de `AND NOT` difere entre bases; os parênteses explícitos do grupo de exclusão
  e das facetas a neutralizam.
