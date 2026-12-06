# Design

## Context

O leitor do guia (`le_guia` em `src/rsl/catalogo.py`) aceita um subitem por linha, no nível
de dois espaços, com continuação por linha indentada que não começa por `-`. Linha aninhada
que começa por `-` cai em "linha fora da gramática". Em script, toda crase que começa por
`python3 -m rsl` é citação; crase sem o prefixo é ignorada. O guia corrente, já commitado,
usa rótulos no plural com itens aninhados e cita comandos sem o prefixo, então hoje os
comandos lidos dessa forma não contariam como citados.

As conferências de papel e de âncora (`skill_papel`, `passo_principal`, `skill_ancora`,
`skill_subordinada`, `comando_ancora`) leem a tabela "Papel das skills", a subseção
"Skills subordinadas" e a marca de principal.

## Goals / Non-Goals

**Goals:** ler a forma do guia corrente; retirar papéis, marca de principal e âncoras; manter
as conferências de existência, órfã, linha única, citação sem sinopse, opção, cobertura,
contagem e bloco gerado.

**Non-Goals:** mudar a contagem de passos ou os marcadores do bloco;
reescrever o conteúdo dos passos.

## Decisions

1. **Plural = singular.** Os dois rótulos levam ao mesmo tipo de subitem; o leitor normaliza
   o rótulo antes de classificar. Alternativa descartada: só plural — obrigaria a reescrever
   os passos que usam `Fonte:` e `Skill:` com valor na linha.
2. **Item como unidade.** O subitem passa a ter uma lista de itens: o valor na linha do rótulo
   (se não vazio) e cada linha aninhada em quatro espaços que começa por `- `. A continuação
   (linha indentada que não começa por `-`) se junta ao último item e o marca como continuado;
   a linha única se confere por item de script.
3. **Primeiro trecho em crase é o comando.** Em item de script, só o primeiro trecho em crase é
   citação, com o prefixo `python3 -m rsl` opcional; os demais (`--gravar` na descrição) são
   texto. Assim a descrição pode citar opção sem virar citação. O mesmo vale para `Script:`
   com valor na linha.
4. **Níveis fixos.** Subitem só em dois espaços e item só em quatro: três espaços ou item sem
   rótulo acima é DADOS. Indentação tolerante esconderia o erro de digitação.
5. **Subpasso pela forma da linha.** No nível do subitem, a linha é rótulo quando o texto antes
   do primeiro `:` tem até duas palavras e nenhuma crase; senão, é subpasso. Assim
   `Skill principal:` continua reprovando como rótulo fora da lista, em vez de virar subpasso em
   silêncio. O subpasso não conta como passo e cobre o passo (decisão do pesquisador): o passo
   que descreve a própria execução em subpassos não precisa de `Apoio:`.
6. **Saída do catálogo.** O índice por skill perde as colunas de papel e de principal/apoio e
   lista os passos que citam; o por comando perde a marca de principal e mantém
   `transversal` quando o comando está na tabela. A visão por passo e o `--json` trazem os
   subpassos. A seção "Papel das skills" e a subseção
   "Skills subordinadas" saem do guia e deixam de ser lidas.

## Risks / Trade-offs

- Sem âncora, nada impede que uma skill seja citada só como apoio periférico; a órfã continua
  sendo a única garantia de integração. Aceito pelo pesquisador.
- Subpasso cobre o passo: um passo sem apoio real passa na cobertura se tiver qualquer linha
  sem rótulo. Aceito pelo pesquisador; `Apoio: lacuna` continua sendo o modo de declarar falta.
- Item de script cujo primeiro trecho em crase não é comando (por exemplo, um caminho de
  arquivo) reprova como citação sem caminho: a forma exige o comando primeiro.
