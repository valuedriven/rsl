# Spec Delta

## MODIFIED Requirements

### Requirement: Documentos do projeto localizados pela configuração
O protocolo SHALL ser localizado pela chave `protocolo` da raiz do `config.toml`; o plano,
as informações gerais e o guia de procedimentos, pelas chaves `[documentos] plano`,
`informacoes_gerais` e `guia`, com caminho relativo à raiz. Nenhum subcomando SHALL localizar esses
documentos por caminho fixo no código. No projeto, eles são `docs/plano.md`,
`docs/informacoes_gerais.md`, `docs/protocolo_busca.md` e `docs/procedimentos.md`.

#### Scenario: Guia localizado pela chave
- **WHEN** `[documentos] guia` aponta outro arquivo, numa cópia, e se executa `catalogo gerar`
- **THEN** o catálogo é derivado desse arquivo

#### Scenario: Nomes do projeto
- **WHEN** a configuração é a do projeto
- **THEN** o protocolo lido é `docs/protocolo_busca.md`
