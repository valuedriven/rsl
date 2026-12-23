# Saída legível dos comandos

## Why

A saída dos comandos é difícil de ler: há linhas de até 640 caracteres, o desfecho fica no
meio do texto e medidas e itens aprovados ocupam a tela tanto quanto os problemas.

## What Changes

- Largura máxima da linha, configurável em `[apresentacao] largura` (padrão 80), em toda
  saída textual, inclusive a ajuda; a quebra não corta texto.
- Todo comando termina com o bloco `RESUMO`; depois, em código diferente de OK, o bloco
  `AÇÕES CORRETIVAS` e a linha do código.
- **BREAKING**: o bloco `AÇÕES CORRETIVAS` passa a sair em todo código diferente de OK, e não
  só na REPROVADO.
- **BREAKING**: saída enxuta por padrão; `--verbose`, aceito por todo comando, acrescenta
  medidas, itens aprovados, tabelas e caminhos de fonte.
- `--json` ganha o campo `resumo` e deixa de trazer `acoes`.

## Capabilities

### New Capabilities
- `apresentacao-da-saida`: largura, ordem final (resumo, ações, código) e modos enxuto e
  verboso.

### Modified Capabilities
- `interface-de-comando`: ação corretiva em todo código ≠ OK, largura dos blocos e remoção
  de `acoes` em JSON.
- `validacao-agregada`: resultado no resumo final e ações de toda citação ≠ OK.

## Impact

`saida.py`, `__main__.py`, `tabela_de_comandos.py`, `achados.py`, `config.py`,
`config.toml`, os comandos que imprimem e o autoteste.

## Fora de escopo

- Arquivos gravados (Markdown, CSV, TOML) e o documento `--json`: sem quebra de linha.
- O conteúdo de `projeto mostrar` e das suas vistas.
- Os significados de `--detalhado` no autoteste e em `projeto avaliar`.
