# Design

## Context

Os caminhos vêm do `config.toml` para os registros de `data/`, as saídas, a análise, o
protocolo e as fontes dos procedimentos. O plano e as informações gerais não têm chave; o
guia e o catálogo estão fixos em `src/rsl/catalogo.py`. `config.py` mantém a tabela das
chaves retiradas, cada uma com a correção na mensagem. `data/` é pasta fechada: só entram os
arquivos das chaves de `[dados]` e os reservados.

## Goals / Non-Goals

**Goals:** renomear e mover numa única passagem, com histórico do git preservado; nenhum
documento lido pelo código localizado por caminho fixo.

**Non-Goals:** reorganizar o conteúdo dos documentos; mudar formato de arquivo; criar
varredura permanente de nome antigo.

## Decisions

- **Mudar o valor, não o nome da chave.** `[dados] registro` e
  `[dados] consulta_terminologica` continuam; só o arquivo muda. Renomear a chave arrastaria
  código, specs e autoteste sem ganho para o pesquisador, que edita o valor. Alternativa
  descartada: chave `consultas_terminologicas`, alinhada ao arquivo.
- **`flexoes` passa a `[dados]`.** Na pasta fechada, o arquivo só é aceito se for o de uma
  chave de `[dados]`; acrescentá-lo a `reservados` o deixaria fora do esquema de caminhos.
  `[documentos] flexoes` entra na tabela de chaves retiradas, com a correção.
- **`protocolo` continua na raiz.** É a chave que localiza o protocolo, e o protocolo não a
  sobrescreve; mover para `[documentos]` mudaria a regra de precedência sem pedido.
- **Chave de documento que aponta arquivo ausente reprova em `documentos conferir`.** É o que
  dá uso às chaves do plano e das informações gerais, que o código não lê: sem a conferência,
  seriam configuração morta, e a renomeação seguinte deixaria referência órfã em silêncio —
  o mesmo defeito de `docs/parametros_complementares.md`.
- **`guia` é chave; o catálogo não ganha chave nesta change.** A change
  `guia-unico-de-procedimentos` retira o arquivo do catálogo; criar `[documentos] catalogo`
  agora seria criar para retirar depois.
- **Referências textuais por substituição conferida.** Arquivos movidos com `git mv`; as
  citações trocadas em README, skills, guia, protocolo, specs e `data/pendencias.json`. O
  catálogo é regenerado, não editado.

## Risks / Trade-offs

- [Citação em prosa que a substituição não alcança, como nome sem extensão] → conferência
  pontual por `grep` dos nomes antigos e dos prefixos `01_`, `02_`, `03_`, com o resultado no
  relato da tarefa; `documentos conferir` cobre os caminhos que o código lê.
- [Change ativa `avaliacao-do-projeto` citava caminhos antigos] → artefatos já ajustados,
  com a chave `[documentos] avaliacao`; ela se implementa depois desta.
- [Cache em `tmp/` ou cópia de trabalho com o caminho antigo] → os caches não guardam o
  caminho de `data/`; `dados conferir` reprova o arquivo antigo que sobrar em `data/`.

## Migration Plan

1. Acrescentar as chaves e a retirada de `[documentos] flexoes` ao esquema, com autoteste.
2. `git mv` dos cinco arquivos e atualização do `config.toml` no mesmo passo.
3. Atualizar as referências e regenerar o catálogo e os procedimentos de busca.
4. Rodar `dados conferir`, `documentos conferir`, `catalogo gerar` e `projeto autoteste`.

Reversão: `git revert` do conjunto; nenhum dado é transformado.
