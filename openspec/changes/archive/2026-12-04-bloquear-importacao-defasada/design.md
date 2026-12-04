# Desenho

## Context

As conferências de STR e de procedimento já existem e alimentam `documentos conferir` e a
cascata. A importação confere arquivo, retorno e identificador antes do Zotero; a nova regra
entra nessa mesma fase, de modo que o lote herda a recusa antes do Zotero.

## Decisions

- **Reutilizar as conferências existentes**, sem segunda implementação: a STR pela conferência
  da estrutura das STRs, e o procedimento pela igualdade com a geração, filtrada pela base da
  execução. Alternativa descartada: rodar `documentos conferir` inteiro, que bloquearia por
  problemas alheios (relatos, registro da validação dessincronizado).
- **A STR defasada bloqueia todas as bases**, porque toda base compõe as STRs; o procedimento
  defasado bloqueia só a sua base.
- **Sem opção de dispensa.** Execução antiga importada depois de mudança na fonte é, por
  definição, defasada; não se afrouxa a guarda para ela passar.
- **Ordem:** a conferência vem depois das regras de uso e de arquivo, para que o erro de uso ou
  de dados continue saindo com o seu código.

## Risks / Trade-offs

- Custo: gerar os procedimentos a cada importação. Aceitável: execução é rara e local.
- Execução já feita na base com procedimento defasado fica sem registro até a regeneração, e,
  então, sai como defasada nas métricas — o comportamento desejado.
