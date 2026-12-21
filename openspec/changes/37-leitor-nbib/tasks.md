# Tarefas

## 1. Leitor MEDLINE e autoteste

- [ ] 1.1 Em `src/rsl/adaptadores/leitores.py`, criar `le_nbib(texto)` conforme o requisito
  "Leitura MEDLINE da exportação do ERIC": tags de 2 a 4 letras, continuação indentada, registro
  novo em `OWN` ou após linha em branco, CRLF, mapa de campos, DOI sem prefixo de URL (só o
  primeiro, como `PRIMEIRO_VALOR`), ano pelos quatro dígitos, `OT` multivalorado com
  `SEPARADOR_VALORES`, tipo canônico com `JOUR` prioritário. Atualizar a docstring do módulo.
  Pronto: as 21 exportações `.nbib` de `tmp/execucoes-2026-12-21/` saem com o número de
  registros que a contagem de `OWN - ERIC` dá.
- [ ] 1.2 Em `_le_arquivo`, despachar `.nbib` para `le_nbib`. Pronto: `le_arquivo` de um `.nbib`
  devolve os registros, e `buscas importar` (`busca/execucao.py`, `prepara`) confere o retorno
  contra eles sem mudança própria.
- [ ] 1.3 Em `src/rsl/autoteste/busca.py`, novo caso `leitor_nbib(ctx, g)` registrado em
  `autoteste/__init__.py` (grupo `busca`), com texto sintético cobrindo os quatro cenários do
  requisito: registro com CRLF e os campos, relatório sem artigo, valor continuado e a
  conferência do retorno de `prepara` sobre um `.nbib` gravado em pasta temporária (ensaio, sem
  `--gravar`). Incluir a contraprova: com `.nbib` fora do despacho, o caso do arquivo falha.
  Pronto: `projeto validar --autoteste --grupo busca` aprova.
- [ ] 1.4 Rodar o autoteste completo e commitar o bloco.
