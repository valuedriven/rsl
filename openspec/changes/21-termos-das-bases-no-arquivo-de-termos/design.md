# Design

## Context

A geração de cada base lê os termos do quadro (via STR) e, da pasta da base, quatro listas
escritas à mão: `[[formas_da_base]]` (`adaptador.toml`), `[[radical]]`, `[[subconjuntos]]` e
`[[reducao]]` (`estrategia.toml`). `sincronia.py` reconcilia as listas com o quadro no
`buscas gerar`, mas só depois que a fonte da base é lida, e a leitura reprova o termo que
saiu do quadro: a sincronia que corrigiria a lista não chega a rodar sem `--gravar`. A change
19 faz do arquivo de termos o único lugar de cada termo (consulta e decisão), sincronizado
com o quadro por construção (`termos validar --gravar`).

## Goals / Non-Goals

**Goals:** nenhum termo listado em arquivo de base; a escolha por base mora na tabela do
termo e some com ele; a forma radical deixa de ser lista e passa a ser derivação.

**Non-Goals:** mudar a composição, as classes de derivação ou a escada de variantes; validar
termos dentro de consultas em prosa.

## Decisions

- **D1. Escolha por base no termo.** `reducao = { <sigla> = "<motivo>" }` e
  `subconjuntos = { <sigla> = ["<id>"] }` na tabela `[[termos]]`. A pasta da base continua
  declarando a estrutura (`[[subconjuntos]]` com `id`, `faceta`, `campo`, `rotulo`;
  `[[consultas_de_campo]]`), mas não os membros. Alternativa descartada: uma subtabela
  `[[termos.bases]]` por base, mais verbosa para o caso comum.
- **D2. Forma radical derivada.** Hoje a sincronia já acrescenta à forma radical o termo da STR
  que ela não alcança e retira o que sai da STR; a lista escrita à mão só guarda a escolha
  de quais termos alcançam os outros, que as classes de derivação declaradas decidem.
  Derivá-la tira a última lista à mão. O ensaio da migração mostra se a derivação reproduz as
  listas atuais; divergência é decisão do pesquisador (incluir no quadro, reduzir ou aceitar a
  forma derivada).
- **D3. Sem formas da base.** Segue a diretriz do pesquisador (2026-12-13): as strings
  respeitam o controle terminológico. `sincronia.py` deixa de existir ou se reduz ao relato
  da diferença, porque não há lista a sincronizar.
- **D4. Ordem.** Depois da change 19, que muda o arquivo de termos e o editor por bloco usado
  para gravar `reducao` e `subconjuntos`; os campos novos são do pesquisador, e o script não
  os escreve, salvo na migração.

## Questões abertas (decisão do pesquisador antes do apply)

- **Q1. Consultas escritas em prosa.** `[[variantes]]` (forma) e `[[curadas]]` (consulta) trazem
  consultas escritas à mão, com termos fora do quadro (por exemplo `ontology development` e
  `learning analytics` nas variantes do ERIC). Opções: (a) fora desta change, como está;
  (b) relatar, sem reprovar, o termo fora do quadro nessas consultas; (c) reprovar.
- **Q2. Divergência da forma radical derivada.** Se a derivação não reproduzir a lista atual de
  alguma base, aceitar a derivada ou manter um mecanismo de exceção.

## Risks / Trade-offs

- A forma radical derivada pode diferir da atual e mudar a busca executada → o bloco de
  migração entrega o diff ao pesquisador antes de gravar.
- Os campos novos no arquivo de termos aumentam a tabela → só nos termos com escolha por base,
  que hoje são poucos.
