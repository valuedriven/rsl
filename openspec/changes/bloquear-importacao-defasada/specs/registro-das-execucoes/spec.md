## ADDED Requirements

### Requirement: Importação recusada com procedimento defasado
`busca importar`, individual e por manifesto, SHALL conferir, entre as regras que não dependem
do Zotero, se cada STR do protocolo é a gerada do quadro terminológico da sua faceta e se o
procedimento gravado da base da execução é igual à geração a partir da sua fonte. Havendo
divergência, o comando MUST recusar a execução com REPROVADO, MUST NOT acessar o Zotero e
MUST NOT gravar o registro das execuções nem o cache; a recusa MUST nomear cada divergência e o
comando que a corrige. Não há opção que dispense a conferência.

#### Scenario: STR defasada
- **WHEN** a STR3 do protocolo traz um termo que não consta do quadro da FCT3 e se executa
  `busca importar wos EB4 exportacao.ris --retorno 183`
- **THEN** a saída nomeia a STR3 e a correção por `termos validar --gravar`, termina com
  REPROVADO, o Zotero não é acessado, e o registro das execuções não muda

#### Scenario: Procedimento da base defasado
- **WHEN** o procedimento gravado da Scopus difere da geração e se importa uma execução da
  Scopus
- **THEN** a saída nomeia a Scopus e a correção por `busca gerar scopus --gravar` e termina com
  REPROVADO, sem gravar

#### Scenario: Procedimento de outra base defasado
- **WHEN** só o procedimento da Scopus difere da geração e se importa uma execução da WoS com
  STRs e procedimento da WoS iguais à geração
- **THEN** a importação da WoS segue

#### Scenario: Lote com base defasada
- **WHEN** o manifesto tem entradas da WoS e da Scopus e só o procedimento da Scopus está
  defasado
- **THEN** nenhuma entrada é importada, o Zotero não é acessado, e a saída lista a recusa da
  entrada da Scopus e termina com REPROVADO
