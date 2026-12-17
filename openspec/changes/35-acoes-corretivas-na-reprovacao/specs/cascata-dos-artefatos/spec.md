# Spec Delta

## MODIFIED Requirements

### Requirement: Estado retrospectivo
`projeto validar --dependencias` SHALL percorrer as arestas e relatar o estado corrente: `construcao` pelo
resultado da verificação, `conferencia` pela última medição contra o limiar, `manual` como
não detectável automaticamente e componente de código como provado pelo autoteste, não
executado por padrão. Aresta `manual` MUST NOT ser apresentada como verificada. Uma
reprovação da verificação SHALL marcar como defasada só a aresta cujo componente de origem
ou de destino ela nomeia. A aresta cuja verificação reprova só por componente alheio a ela
SHALL sair como `ok na aresta`, com remissão à reprovação, e a reprovação SHALL ser relatada
uma vez, sob o componente que ela nomeia. Reprovação que não nomeia componente do
grafo SHALL sair como `reprovado, não localizado`, uma vez, e MUST NOT marcar aresta alguma
como defasada nem como `ok`. Cada aresta que leva a REPROVADO e cada reprovação não
localizada SHALL ter ação corretiva: na aresta com comando de regeneração declarado, esse
comando com `--gravar`; na de conferência, a ação da métrica.

#### Scenario: Defasagem
- **WHEN** a `STR3` difere da string gerada do quadro
- **THEN** a aresta correspondente é relatada como defasada

#### Scenario: Reprovação alheia à aresta
- **WHEN** a verificação `documento_coerente` reprova só pela pasta da ERIC
- **THEN** as arestas `FCT → QT` e `FCTn → QTn` saem como `ok na aresta`, com remissão, e a
  reprovação aparece uma vez, sob o componente `ADP`

#### Scenario: Reprovação não localizada
- **WHEN** uma verificação reprova sem nomear componente do grafo
- **THEN** a saída traz `reprovado, não localizado` uma vez, e nenhuma aresta sai como `ok`
  por causa dela

#### Scenario: Métrica sem dado
- **WHEN** a recuperação das sementes não foi medida
- **THEN** a aresta de conferência sai como `sem dado`, e não como `ok`

#### Scenario: Aresta manual
- **WHEN** a aresta da questão para os objetivos é `manual`
- **THEN** ela é listada como `não detectável`, com a skill que a revisa

#### Scenario: Componente de código
- **WHEN** a aresta é de código e o autoteste não foi executado nesta chamada
- **THEN** o estado sai como `prova no autoteste, não executada`, e não como `ok`

#### Scenario: Grafo sem defeito
- **WHEN** todas as arestas de construção estão atualizadas
- **THEN** o comando termina com OK

#### Scenario: Ação da aresta defasada
- **WHEN** a aresta `ADP → PROC` está defasada e declara o comando `buscas gerar`
- **THEN** o bloco `AÇÕES CORRETIVAS` traz `python3 -m rsl buscas gerar --gravar`
