# Proposta

## Why

Quatro nomes da superfície dos scripts colidem com a ontologia da revisão: `busca` designa a
pasta da base; "sonda" (EB5) confunde-se com sondagem de sintaxe; `triagem` substitui a
filtragem do RS Banyan; e CT, coluna "Execução" e rótulo "Fonte" duplicam outros conceitos.

## What Changes

- **BREAKING** `busca iniciar|gerar` → `base iniciar|gerar`.
- **BREAKING** `triagem derivar` → `filtragem derivar`; `[saidas] ordem_triagem` →
  `ordem_filtragem`; `capacidade_triagem` → `capacidade_filtragem`; indicador
  `volume_triagem` → `volume_filtragem`.
- **BREAKING** Protocolo: seção "Quadros terminológicos" com `### QTn (FCTn)`; coluna
  "Modo de execução". Guia: rótulos `Documento`/`Documentos`. Grafo: componentes `QT`/`QTn`.
- **BREAKING** Papel "sonda" → "expressão de controle" (`controle` em chave e JSON).
- Nomes antigos saem com USO, PROTOCOLO_ILEGIVEL ou CONFIGURACAO, sem alias.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `interface-de-comando`, `gramatica-do-protocolo`, `leitura-do-protocolo`,
  `catalogo-de-apoio`, `derivacao-das-expressoes`, `relatorio-de-indicadores`.

## Impact

Parser, gramática, leitores, saídas, autoteste, `config.toml`, protocolo, guia, grafo,
skills, specs e README. Registros e histórico não se reescrevem.

**Fora de escopo:** verbos `validar`; `projeto avaliar`; "registro"; coluna "Fonte" do
procedimento §1; prosa e reorganização de pacotes (sem change).
