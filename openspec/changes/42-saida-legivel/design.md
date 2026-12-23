# Design — saída legível

## Context

São 33 subcomandos, que imprimem com `print` espalhado por cerca de 30 módulos (mais de 400
chamadas fora do autoteste). Já existem pontos únicos: `saida.py` (códigos, coletor de ações,
`bloco_acoes` quebrado em 100 colunas, `em_json`), `__main__._fecha` (bloco de ações e linha
do código), `achados.py` (blocos de RELATOS e PROBLEMAS, também em 100 colunas) e a
`tabela_de_comandos` (declaração única das opções). `--verbose` existe só no autoteste.

Medição de 2026-12-22, no projeto real, sem `--gravar`: `protocolo validar` tem 82 de 102
linhas acima de 80 caracteres (a maior com 640); `projeto mostrar`, 54 de 227; `indicadores
medir --recuperacao`, 59 de 106, quase todas itens "atualizada".

## Goals / Non-Goals

**Goals:** largura garantida por construção; fecho único (`RESUMO`, ações, código) montado
num só ponto; modo enxuto e verboso com a mesma regra em todos os comandos.

**Non-Goals:** reescrever os textos das mensagens; mudar arquivos gravados, o documento
`--json` (além de ganhar `resumo` e deixar de trazer `acoes`) ou o conteúdo das vistas de
`mostrar`.

## Decisions

1. **Quebra no fluxo de saída, não em cada `print`.** No `main`, o stdout e o stderr do
   subcomando passam por um fluxo que quebra cada linha na largura (`textwrap`, sem partir
   palavra nem hífen; recuo da continuação = recuo da linha + 2, ou + 4 em linha de lista
   `  - `). Assim nenhum comando consegue imprimir linha longa, nem o código novo. O fluxo
   fica fora do caminho de `em_json`/`imprime_json`, que escreve no destino reservado sem
   quebra. A ajuda do argparse recebe `width` = largura no formatter. Alternativa recusada:
   envolver cada `print` numa função — 400 pontos, e o próximo `print` escaparia.
2. **Tabelas largas viram lista.** A quebra genérica mantém a largura, mas desalinha colunas.
   As tabelas de largura fixa (`protocolo validar`, `projeto mostrar --configuracao`, a
   tabela das citações do `--tudo`) passam a sair como `chave: valor` quando a linha
   tabular não couber; o fluxo continua como rede de proteção.
3. **`RESUMO` declarado pelo comando, impresso pelo `main`.** `saida.py` ganha um coletor de
   resumo empilhável, como o de ações (`em_resumo`, `registra_resumo`). O `main` imprime, na
   ordem, `RESUMO`, `AÇÕES CORRETIVAS` (código ≠ OK) e a linha do código. Sem resumo
   declarado, sai a linha de defeito do script, como `ACAO_NAO_DECLARADA` — e o autoteste a
   cobra. Com `--json`, `imprime_json` injeta `resumo`; ações corretivas são só da forma
   textual.
4. **Ações em todo código ≠ OK.** `garante_acao` passa a valer para todo código ≠ OK.
   As exceções tipadas (`ConfiguracaoInvalida`, `ProtocoloInvalido`, `DadosInvalidos`,
   `FonteExterna`) declaram a ação junto da mensagem; o erro de uso do `_Parser` declara
   `python3 -m rsl <componente> <ação> -h`. As ações de `PARCIAL` vêm do autoteste e da
   validação agregada.
5. **Verbosidade por coletor, não por `if` em cada comando.** `--verbose` é declarado uma vez
   e acrescentado a todo comando pela montagem da tabela (sai das `restritas`). `saida.py`
   expõe `detalhe(...)`, que só imprime em modo verboso; o modo é lido de um estado do
   `main`, empilhável para as chamadas aninhadas do autoteste e do `--tudo`. Os achados de
   tipo em `SEM_ACAO` passam a ser detalhe em `achados.py`, sem tocar os chamadores.
6. **Largura no `config.toml`.** Seção nova `[apresentacao]`, chave `largura`, opcional
   (`OPCIONAIS`), padrão 80, domínio 40–200. O `main` lê a chave direto do arquivo antes de
   montar o parser, para a ajuda e o erro de uso respeitarem a largura configurada; se o
   arquivo estiver ausente ou ilegível, ou a chave faltar ou estiver fora do domínio, vale
   80 (a mensagem de configuração inválida também usa 80). `LARGURA_DA_ACAO` e
   `LARGURA_DO_BLOCO` passam a ler a largura em uso.

## Risks / Trade-offs

- **Comando copiado em duas linhas.** A quebra pode partir um comando entre crases; já
  acontece no bloco de ações e foi aceito. A leitura de blocos (`le_bloco_acoes`) já
  desfaz a quebra.
- **Autoteste que casa texto.** Casos que conferem linha da saída enxuta ou relato de medida
  vão precisar de `--verbose` ou da leitura sem quebra; o executor corrige o caso, nunca
  afrouxa a conferência.
- **Linha de palavra indivisível.** Um caminho longo passa da largura; é a única exceção, e
  o autoteste a distingue.
- **Limite de cinco linhas do `RESUMO`.** Escolha de legibilidade; comandos com muitas
  contagens (como `projeto validar --tudo`) agregam por código.
