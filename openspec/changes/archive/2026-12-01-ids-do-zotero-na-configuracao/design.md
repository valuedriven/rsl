# Design

## Context

Ver `proposal.md` — Why. O estado atual que condiciona o desenho:

- `Configuracao.biblioteca()` devolve o valor de `[zotero] biblioteca` normalizado; a
  normalização aceita `groups/<id>`, `users/<id>` e o endereço da biblioteca de grupo no site.
- `Configuracao.buscas()` devolve `(biblioteca, nome)`, com a biblioteca de `[zotero] library`
  ou, sem ela, a de `[zotero] biblioteca`; `zotero.colecao_das_buscas()` localiza a coleção
  pelo nome na raiz, com um GET em `/<biblioteca>/collections/top` paginado.
- `sementes` já usa a chave da coleção direto (`le_colecao`), mas, na via local, uma chave
  morta devolve 200 com zero itens: a cópia seria gravada vazia.
- A API local do Zotero responde `GET /api/<biblioteca>/collections/<chave>` com 200, a chave
  e `parentCollection`, ou 404 quando a chave não existe na biblioteca (conferido nas duas
  formas para as coleções em uso).
- O projeto recusa chave retirada com mensagem própria (`RETIRADAS`), para não haver segunda
  fonte que divirja em silêncio.

## Goals / Non-Goals

**Goals:**

- Uma nomenclatura única para as duas coleções: `seeds_*` e `search_*`, cada par com
  biblioteca e coleção obrigatórias.
- Endereçamento por chave, validado na carga, com conferência de existência no ponto de uso.
- O defeito que motivou a mudança (nome ou endereço no lugar da chave) reprova na carga, e
  não adiante como coleção ausente ou vazia.

**Non-Goals:**

- Alterar o formato da cópia (`[dados] zotero`), o cálculo do identificador da execução ou a
  organização das subcoleções por base e por execução.
- Alterar a via de acesso, as credenciais ou a leitura por `sementes completar`.
- Migrar automaticamente o `config.toml`: a renomeação é do pesquisador, guiada pela mensagem.

## Decisions

### Nomes das chaves

`seeds_library`, `seeds_collection`, `search_library`, `search_collection`. O par das sementes
e o das buscas ficam simétricos, e o prefixo diz a qual coleção a chave pertence. Alternativa
descartada: manter `search_collection` como único nome sem prefixo, o que repetiria a
assimetria que gerou o defeito. `search_collection` conserva o nome porque o que muda é o
conteúdo (nome → chave), não o papel.

### Forma estrita na carga

- Biblioteca: `^(groups|users)/\d+$`. O endereço do site deixa de valer, e a normalização
  correspondente sai de `biblioteca_zotero`, que passa a só conferir a forma.
- Coleção: `^[A-Z0-9]{8}$` — a forma das chaves do Zotero. O alfabeto real do Zotero é mais
  estreito (sem `0`, `1`, `O`, `L`), mas apertá-lo acoplaria a validação a um detalhe que pode
  mudar; a forma de oito maiúsculas já separa chave de nome, que é a classe de erro observada.
- Alternativa descartada: validar só o tipo e o vazio, como hoje. Foi o que permitiu
  `search_collection = "buscas"` passar pela carga e falhar longe da causa.

### Chave usada direto, com conferência de existência

`buscas()` devolve `(search_library, search_collection)` sem consultar o Zotero; a
conferência fica no ponto em que a coleção é usada. Uma função única lê
`/<biblioteca>/collections/<chave>`:

- 404 → DADOS nomeando biblioteca e chave, antes de qualquer escrita.
- Para a coleção das buscas, `parentCollection` preenchido → DADOS dizendo que ela fica na
  raiz.
- 200 → prossiga.

Para as sementes, a mesma conferência precede `le_colecao`, porque a via local mascara a
chave morta com 200 vazio. Custo: um GET por invocação. Para as buscas, o número de pedidos
cai: a listagem paginada da raiz sai e entra um GET único.

Alternativa descartada: confiar no 404 de `le_colecao`. Na via web ele funciona, na local não,
e a diferença entre as vias é justamente o que o projeto evita.

### Sem padrão entre as bibliotecas

As quatro chaves entram no esquema como obrigatórias e `OPCIONAIS` fica vazio. `search_library`
não cai mais na biblioteca das sementes: são grupos distintos (`5969244` e `6781444` no
projeto), e um padrão que atravessa grupos não tem leitura correta. O `exige()` deixa de ser
necessário para essas chaves.

### Renomeação como chave retirada

`RETIRADAS` ganha `zotero.biblioteca`, `zotero.colecao` e `zotero.library`, cada uma com
"renomeada para `[zotero] <novo>`; renomeá-la, mantendo o valor". Assim um `config.toml`
desatualizado recebe a correção, em vez de "chave desconhecida".

### Autoteste dos casos invertidos

Os testes que hoje provam o comportamento antigo passam a provar o novo:

- endereço do site deixa de valer (hoje `passa`, vira `testa`);
- `search_collection = "buscas"` reprova na carga;
- falta de `seeds_library` ou `search_library` reprova a carga, e não só o uso;
- existe teste de que a chave de outra biblioteca não é procurada (sem padrão).

Um teste que só trocasse os nomes das chaves deixaria o defeito passar; por isso cada caso
acima tem uma asserção que falha se o comportamento antigo voltar.

## Risks / Trade-offs

- [Chave válida rejeitada pela forma de oito caracteres] → A forma é a das chaves do Zotero;
  se o Zotero mudar, a mensagem nomeia a chave, e o ajuste é de uma expressão.
- [Um GET extra por invocação das sementes] → Só na invocação que lê a coleção, e substitui
  nada na via das sementes; nas buscas, substitui uma listagem paginada.
- [config.toml antigo quebra a carga] → É o efeito desejado; a mensagem de `RETIRADAS` diz o
  novo nome, e o valor não muda.
- [A conferência de raiz recusar uma coleção legítima] → A coleção das buscas sempre foi
  procurada na raiz; a recusa só aparece quando a chave aponta para subcoleção, que é engano
  de configuração.

## Migration Plan

1. Renomear as quatro chaves no `config.toml`, mantendo os valores; o `search_collection` que
   hoje traz um nome precisa da chave correspondente.
2. Conferir com `python3 -m rsl configuracao mostrar`, que passa a exibir os novos nomes.
3. Rodar `python3 -m rsl projeto autoteste` sobre a configuração do projeto.
4. Reverter é renomear de volta: nenhum dado do Zotero é tocado por esta mudança.
