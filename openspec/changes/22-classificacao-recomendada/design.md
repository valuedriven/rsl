# Design

## Contexto

O campo da recomendação aparece em 11 módulos de `src/rsl` e no autoteste. Quem lê o campo
pergunta "há recomendação?" testando se ele é verdadeiro (`decisao.linha_da_tabela`,
`decisao.so_sugestoes`, o cálculo do `termo_recomendado` em `registro.py`, a linha sugerida
em `validacao.py`). Hoje o vazio responde "não". Com os dois valores novos, o campo fica
preenchido também quando não há recomendação de linha. Por isso cada leitura passa a
perguntar pelo valor (`descritor` ou `sinônimo`), e não pela presença.

O esquema do arquivo de termos reprova campo desconhecido. Assim, o arquivo real deixa de
ser lido no momento em que o código passa a usar o nome novo.

## Metas e não metas

**Metas:** gravar o campo sempre no termo consultado; o nome novo; leitura coerente com
`termos_localizados`; migração do arquivo real sem nova consulta.

**Não metas:** mudar a linha esperada, a validação completa, o aceite ou o cálculo do
`termo_recomendado`.

## Decisões

1. **Sem alias para o nome antigo.** O nome antigo reprova como campo desconhecido, como
   qualquer outro. Um alias seria uma tolerância permanente para um caso que só existe uma
   vez. A garantia vem da construção: o esquema conhece um único nome.
2. **Renomear a chave por substituição de texto.** A troca de `^recomendacao = ` por
   `classificacao_recomendada = ` em `docs/protocolo/termos.toml` é mecânica, mantém a
   posição do campo e não muda valor nenhum. Ela é feita no mesmo bloco em que o esquema
   muda, para o projeto continuar legível na branch. O pesquisador pediu a renomeação. Ela
   não grava fonte externa nem decide nada.
3. **Derivar na leitura e gravar pelo `--gravar`.** Um termo consultado sem o campo é lido
   como `sugestão` ou `sem sugestões`, conforme `termos_localizados`, do mesmo jeito que o
   aceite do termo sem sugestões já é derivado. O `termos validar --gravar` regrava as linhas
   da consulta e grava o valor. Os termos já consultados (140 sem o campo hoje) não precisam
   de requisição. A gravação no projeto real é passo do pesquisador.
4. **Coerência por construção na leitura.** Um valor que contradiz `termos_localizados`
   reprova com PROTOCOLO_ILEGIVEL. Com isso, `so_sugestoes` e `sem_sugestoes` passam a
   concordar com o campo por garantia, e não por conferência.
5. **Valores com acento e espaço** (`sugestão`, `sem sugestões`), como `sinônimo` e como o
   marcador `["sem sugestões"]` que já existe.

## Riscos e contrapartidas

- **Conflito com alterações não commitadas no `main`.** A substituição da chave toca linhas
  vizinhas de `aceite_ReT` e de `termo_adotado`, que hoje têm alteração não commitada no
  `main`. Pré-requisito: o pesquisador commita essas alterações antes do apply, e o worktree
  nasce delas.
- **Leitor esquecido que ainda testa a presença do campo.** Um `sugestão` tratado como
  recomendação imporia linha. Contraprova no autoteste: "Sugestão tratada como descritor".
