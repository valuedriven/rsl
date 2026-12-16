# Proposal

## Why

`[protocolo] geral` e `[protocolo] analise` são os dois únicos arquivos do protocolo em
Markdown: nenhuma gramática os descreve, nenhuma leitura os confere, e o protocolo consolidado
(change 32) não pode montá-los como monta os demais. O nível dos títulos já está errado em
`geral.md` ("Especificação da temática" no nível de "Etapa 2").

## What Changes

- `[protocolo] geral` e `[protocolo] analise` passam a TOML, com esquema na gramática, e
  entram no conjunto de arquivos lidos e conferidos do protocolo: fora do esquema, reprovam
  com PROTOCOLO_ILEGIVEL em qualquer subcomando que lê o protocolo.
- `projeto mostrar --gramatica` traz um grupo para cada um.
- O conteúdo migra sem alteração de redação; os títulos do RS Banyan (Etapa 1, Etapa 2)
  ficam nas declarações.
- Identificadores sem colisão: os níveis de formalização passam a `FORn` (FOR1…FOR4) e as
  ferramentas de `[protocolo] instrumentos`, de `Fn` a `FERn`, em todos os arquivos que as
  citam.

Fora de escopo: gerar o documento legível desses arquivos (change 32); extrair parâmetro
da prosa (o recorte temporal continua no CE1 e em `[padroes] recorte_ano_min`); corrigir as
referências bibliográficas (conferência pela skill `conferir-referencia`, à parte); o
cabeçalho do modelo RS Banyan, que vai para o modelo do protocolo na change 32.

## Capabilities

### New Capabilities

### Modified Capabilities
- `arquivos-do-protocolo`: o protocolo lido dos arquivos inclui `geral` e `analise`.
- `gramatica-do-protocolo`: o contrato traz grupo para `geral` e `analise`; formas `FORn` e `FERn`.

## Impact

`config.toml`, `src/rsl/config.py`, `src/rsl/dominio/` (esquema e dois módulos novos),
`src/rsl/dominio/instrumentos.py`, `docs/protocolo/instrumentos_ferramentas.toml` e
`procedimentos.toml`, `src/rsl/contexto.py`, `src/rsl/avaliacao/etapa.py`, autoteste (`gramatica`,
`arquivos-do-protocolo`, `configuracao`), skills `analisar-conteudo-dos-estudos`,
`conferir-referencia` e `definir-conjunto-semente`, `guia/fluxo.md`, `docs/gestao/escopo.md`,
README.
