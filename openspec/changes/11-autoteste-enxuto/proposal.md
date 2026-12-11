# Proposta

## Why

O autoteste é o maior custo de tempo de ferramenta dos agentes. A saída padrão tem centenas
de linhas, que entram no contexto a cada execução. O grupo `gramatica` sozinho dura 32,6 s
dos 44 s decorridos, e o restante espera por ele.

## What Changes

- **BREAKING** Por padrão, o autoteste traz uma linha por grupo, com o nome e o resultado,
  e a conclusão. Os casos que falharam aparecem sob o grupo deles.
- `--verbose` traz a saída padrão atual: falhas, casos não executados e resumo com
  contagens. `--detalhado` implica `--verbose`.
- O grupo `gramatica` passa a ter vários grupos, repartidos por documento, com a mesma chave.
  `--grupo gramatica` continua selecionando todos.

## Fora de escopo

- Mudar casos, contagens, códigos de saída ou o significado de `--grupo` e `--tempo`.
- Acelerar outros grupos.

## Capabilities

### New Capabilities

### Modified Capabilities

- `interface-de-comando`: saída padrão do autoteste e opção `--verbose`.
