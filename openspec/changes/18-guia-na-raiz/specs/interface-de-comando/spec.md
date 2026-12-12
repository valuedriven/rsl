## MODIFIED Requirements

### Requirement: Documentos do projeto localizados pela configuração
O protocolo de busca SHALL ser localizado pelas chaves de arquivo de `[protocolo]` do
`config.toml` (`[protocolo] questoes`, `[protocolo] controle_terminologico`, `[protocolo] expressoes`, `[protocolo] criterios`, `[protocolo] revocacao`, `[protocolo] fontes`, `[protocolo] procedimentos` e `[protocolo] instrumentos`),
e o protocolo de análise, por `[protocolo] analise`; as informações gerais, por `[protocolo] geral`;
o guia de procedimentos, pelas chaves de `[guia]`; o plano, pelas chaves de `[gestao.plano]`; todos
com caminho relativo à raiz. Nenhum subcomando SHALL localizar esses documentos por caminho
fixo no código.

#### Scenario: Guia localizado pela chave
- **WHEN** `[guia] fluxo` aponta outro arquivo, numa cópia, e se executa `projeto gerar --catalogo`
- **THEN** o catálogo é derivado desse arquivo

#### Scenario: Nomes do projeto
- **WHEN** a configuração é a do projeto
- **THEN** o protocolo lido são os arquivos dessas oito chaves, e `projeto mostrar --configuracao` exibe
  o caminho de cada uma

#### Scenario: Protocolo de busca apontado noutra cópia
- **WHEN** `[protocolo] expressoes` aponta outro arquivo, numa cópia
- **THEN** todos os subcomandos leem esse arquivo, e `projeto mostrar --configuracao` exibe o caminho e
  a chave `[protocolo] expressoes`
