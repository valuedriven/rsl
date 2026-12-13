# Design

## Context

Hoje a leitura (`termos/registro.py: le`) junta dois textos, o do registro de consultas
(`[execucao] consultas`, reescrito inteiro pelo script) e o do arquivo de termos (`[protocolo]
termos`, do pesquisador, que o script só altera por bloco), numa visão por termo. A gravação
(`grava`) escreve os dois com `ctx.grava_varios`, tudo ou nada. Os dois esquemas estão em
`termos/esquema.py` (registro) e `dominio/termos.py` (arquivo de termos). A sincronização por
bloco (`sincroniza_texto_termos`) já preserva comentários e campos e já insere
`aceite_ReT = ""` depois da linha `termo`; `termo_adotado = ""` ainda não é inserido.

## Goals / Non-Goals

**Goals:** um arquivo por termo com a consulta e a decisão; o script nunca reescreve linha do
pesquisador; migração dos dados atuais sem perda, conferida campo a campo.

**Non-Goals:** mudar o que a consulta grava, o cálculo da recomendação, o aceite ou a adoção;
comando de migração permanente (não há nome nem caminho de transição no produto).

## Decisions

- **D1. Editor de campos por bloco.** A gravação reescreve, em cada bloco `[[termos]]`, só as
  linhas das chaves da consulta (com as continuações de lista em várias linhas, pelo
  equilíbrio de colchetes) e as insere na forma canônica de uma linha, logo depois da linha
  `termo`, na ordem do requisito; depois delas, quando ausentes, `termo_adotado = ""`
  (todo termo consultado: o pesquisador pode registrar o termo de sua preferência) e
  `aceite_ReT = ""` (termo que aguarda aceite), nessa ordem. Campo já presente fica onde
  está. Bloco cujo texto não muda fica byte a byte. Alternativa descartada: regravar o
  arquivo inteiro a partir dos dados lidos, que apagaria comentários e a disposição do
  pesquisador.
- **D2. Leitura de um só texto.** `le` passa a ler só o arquivo de termos; a visão por termo
  continua a mesma para os consumidores (`validacao`, `consistencia`, `decisao`, `quadro`).
  O nome interno da chave do termo na visão é detalhe de implementação; o arquivo usa `termo`.
- **D3. Esquema único.** Os campos da consulta entram em `dominio/termos.py` (`T_TERMOS`), com
  os domínios de `origem_da_consulta` e `recomendacao`; a tabela `T_CONSULTAS` e o grupo da
  gramática saem. Erro de forma ou domínio é PROTOCOLO_ILEGIVEL, como no resto do arquivo.
  A coerência `origem_da_consulta` ↔ `consultado_em` passa à leitura do arquivo de termos.
- **D4. Gravação de um arquivo.** `grava` escreve só o arquivo de termos, ainda pela conferência
  contra o texto lido (`gravacao-das-fontes`). A dessincronia entre os dois arquivos e o seu
  caso de autoteste saem; a dessincronia com o quadro continua.
- **D5. Migração única fora do produto.** Um script descartável (na pasta de rascunho da
  sessão, não em `src/`) lê os dois arquivos com o leitor atual, grava os campos da consulta
  em cada tabela do arquivo de termos pelo editor de D1 e confere que a visão lida depois é
  igual à de antes, termo a termo e campo a campo. Roda no fim, como passo do pesquisador,
  porque grava o arquivo de termos real; o registro e a chave `[execucao] consultas` saem
  no mesmo passo.

## Risks / Trade-offs

- O arquivo de termos cresce cerca de cinco linhas por termo → a ordem fixa (consulta antes
  da decisão) mantém a decisão no fim da tabela, à vista.
- O pesquisador pode editar um campo da consulta sem `origem_da_consulta = "manual"` → a
  leitura não distingue; o recálculo de `termo_recomendado` no `--gravar` sobrescreve só esse
  campo, como hoje.
- Lista em várias linhas escrita à mão → o editor a reconhece por colchetes; o autoteste prova
  o caso.
