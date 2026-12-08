# Proposta

## Why

Os atributos de um termo estão espalhados por três arquivos que repetem o termo: o registro
da validação, as exceções de flexão e as listas de cada `estrategia.toml`. Por isso surgem
exceções órfãs, listas defasadas e plural errado (`pedagogical content knowledges`), que só a
conferência posterior acusa. A contagem é declarada locução por locução, cerca de 50 entradas
"educação X".

## What Changes

- **BREAKING** `data/termos.toml` (`[dados] termos`): atributos do termo × idioma, escritos
  pelo pesquisador (aceite, termo adotado, recusa, contagem, formas, equivalência, nota de
  escopo), e contagem pela palavra principal da locução (`[[palavras]]`).
- **BREAKING** `data/consultas_terminologicas.toml` (`[dados] consultas`) substitui
  `[dados] validacao`, só com os campos do script.
- **BREAKING** `[dados] flexoes` é retirado; uma migração única converte os três arquivos.
- `termos validar --gravar` sincroniza os dois arquivos com o quadro.
- As listas da `estrategia.toml` citam termos do quadro; `busca gerar --gravar` as sincroniza.
  Formas só da base ficam no `adaptador.toml`.

## Capabilities

### New Capabilities

- `gestao-dos-termos`.

### Modified Capabilities

- `flexao-dos-termos`, `validacao-terminologica`, `interface-de-comando`,
  `adaptador-de-base`, `cobertura-por-base`, `gramatica-do-protocolo`.

## Fora de escopo

- O quadro do protocolo continua sendo a fonte dos termos.
- Raiz pura, grafias, família de derivação, TG/TE/TR, gênero, conjugação.
- Biblioteca de flexão.
