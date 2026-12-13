## MODIFIED Requirements

### Requirement: Ensaio seco por campo
`termos ensaiar` SHALL procurar os termos de cada faceta no título, nas palavras-chave e
no resumo de cada semente, por frase inteira e sem distinguir acento nem caixa, e imprimir
cada termo encontrado com o campo onde apareceu. Os termos de cada faceta SHALL ser os da
STR, com as formas de plural que ela traz. O comando MUST NOT gravar arquivo.

#### Scenario: Termo só no resumo
- **WHEN** o termo `ontology` da FCT1 aparece no resumo e não aparece no título
- **THEN** o ensaio imprime `ontology` na FCT1 dessa semente com a marca do resumo

#### Scenario: Nada gravado
- **WHEN** se executa `termos ensaiar`
- **THEN** nenhum arquivo do projeto é criado ou alterado

#### Scenario: Plural no título
- **WHEN** a STR2 traz `"trilha de aprendizagem"` e `"trilhas de aprendizagem"`, e o título
  de uma semente diz "trilhas de aprendizagem"
- **THEN** o ensaio imprime `trilhas de aprendizagem` na FCT2 dessa semente com a marca do
  título, e a FCT2 não aparece como alinhada sem termo
