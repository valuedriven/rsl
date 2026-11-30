# Spec Delta

## ADDED Requirements

### Requirement: Cobertura confere as classes de derivação
Para cada classe declarada em `[cobertura] derivacoes`, a conferência SHALL recalcular, a
partir da STR visual, as formas que a base deveria conter: `morfologia` (número e gênero),
`radical` (forma radical declarada), `singular` (forma singular) e `padrao` (variantes de
locução). Forma presente por classe não declarada MUST reprovar a base, nomeando a classe e
o termo. A conferência SHALL relatar a cobertura por classe, sem confundir cobertura com
recall.

#### Scenario: Variante de padrão presente
- **WHEN** a base declara `padrao` e o bloco traz `prática de ensino` para `prática educacional`
- **THEN** a conferência não reprova por essa variante e a relata como cobertura da classe
  `padrao`

#### Scenario: Variante de padrão não declarada
- **WHEN** a base não declara `padrao` e o bloco traz `educational practice` para
  `prática educacional`
- **THEN** a conferência reprova a base, nomeando a classe `padrao` e o termo

#### Scenario: Singular declarado
- **WHEN** a base declara `singular` e o bloco traz `prática educacional` para
  `práticas educacionais`
- **THEN** a conferência não reprova por essa forma

#### Scenario: Cobertura por classe
- **WHEN** a conferência termina
- **THEN** o relato mostra, por faceta e classe, quantos termos da STR visual estão no bloco,
  quantos foram alcançados e quantos ficaram fora
