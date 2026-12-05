# Proposta

## Why

O protocolo de busca é localizado por uma chave solta na raiz do `config.toml`, fora de
`[documentos]`, e o protocolo de análise fica nessa seção com nome próprio. Os dois
protocolos passam a ficar juntos na subseção `[documentos.protocolo]`, e todo documento
apontado pela configuração passa a ter a mesma conferência de arquivo ausente.

## What Changes

- **BREAKING**: a chave `protocolo` da raiz passa a `[documentos.protocolo] busca`; a chave
  `[documentos] protocolo_analise`, a `[documentos.protocolo] analise`. As duas antigas
  reprovam com CONFIGURACAO, e a mensagem nomeia a chave nova.
- A conferência de documento ausente cobre toda chave de `[documentos]`, incluindo as da
  subseção. O protocolo de busca ausente continua barrado na carga (CONFIGURACAO), agora
  nomeando `[documentos.protocolo] busca`.
- `config.toml`, README e mensagens passam a usar os nomes novos.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `interface-de-comando`: localização dos protocolos, código CONFIGURACAO, conferência de
  documento ausente e chaves retiradas.

## Fora de escopo

- Renomear `[documentos]` ou mover outras chaves.
- Alterar o conteúdo ou a gramática dos protocolos.

## Impact

`src/rsl/config.py`, `contexto.py`, `coerencia.py`, `relatorio.py`, `avaliacao/etapa.py`,
autotestes de configuração, avaliação, versão e validação; `config.toml`, `README.md`,
`docs/procedimentos.md` e a skill `analisar-conteudo-dos-estudos`.
