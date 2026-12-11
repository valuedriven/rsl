# Proposta

## Why

O `Contexto` só cobre a leitura. Cada gravador de arquivo-fonte (arquivo que a própria
execução leu) decide sozinho se confere a leitura: `expressoes gerar` e `termos validar`
conferem, com código duplicado; termos, sondagens e registro das execuções não. Uma edição do
pesquisador durante a execução pode se perder sem aviso.

## What Changes

- A gravação de um arquivo-fonte passa pelo `Contexto`, que confere o texto lido, preserva a
  quebra de linha e grava de forma atômica (um arquivo ou vários, tudo ou nada).
- Todo comando que grava um arquivo-fonte recusa a gravação quando o arquivo mudou desde a
  leitura. Para a sincronização de termos, `buscas sondar --gravar`, `buscas importar`,
  `buscas versionar`, `buscas expurgar` e `corpus deduplicar`, isso é comportamento novo.
- O `Contexto` passa a ter um destino de gravação em memória, para o autoteste.

## Capabilities

### New Capabilities
- `gravacao-das-fontes`: gravação de arquivo-fonte conferida contra a leitura da mesma execução.

### Modified Capabilities

(nenhuma)

## Fora de escopo

- Arquivos de saída (procedimentos gerados, relatórios, protocolo legível, cópias, manifestos).
- O formato do registro das execuções e a seleção feita pelas análises (changes 13 e 14).

## Impact

`contexto.py`, `geracao.py`, `termos/validacao.py`, `termos/registro.py`, `sondagens.py`,
`busca/registro.py` e os grupos do autoteste `arquivos-do-protocolo`, `geracao`, `validacao`,
`procedimentos` e `busca`.
