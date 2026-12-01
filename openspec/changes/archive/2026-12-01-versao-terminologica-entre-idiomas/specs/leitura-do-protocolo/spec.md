# Spec Delta

## MODIFIED Requirements

### Requirement: Célula vazia admitida no controle terminológico
Uma célula de idioma de qualquer linha do CT MAY estar vazia. A conferência MUST NOT
reprovar a célula vazia: sem decisão de validação, as linhas de descritores e de sinônimos ou
relacionados ficam vazias, e essa é a classificação correta. A célula vazia de outro idioma,
numa linha em que a língua nativa tem termo, é pendência de `termos validar`
("Completude de idiomas na etapa 1", em `validacao-terminologica`), e não reprovação.

#### Scenario: Linha de descritores vazia
- **WHEN** nenhuma célula da linha "Descritores correspondentes" do CT2 tem termo
- **THEN** `--conferir` não reprova por célula vazia

#### Scenario: Célula vazia com termo na língua nativa
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do CT1 está vazia e a de `pt`
  tem termo
- **THEN** `--conferir` não reprova por célula vazia

### Requirement: Conferência estrutural entre idiomas do quadro
`documentos conferir` SHALL relatar, sem reprovar, por faceta e idioma, a contagem de termos
em cada linha, de células vazias e de células com o marcador "sem equivalente", e cada forma
que aparece em linhas diferentes entre idiomas do mesmo CT, exibindo a forma de cada idioma e
a linha. A comparação entre idiomas SHALL ignorar caixa e pontuação e MUST preservar os
acentos: a grafia que só difere no acento é outra forma. A conferência é lexical: MUST NOT parear formas diferentes que
designem o mesmo conceito, e a saída MUST declarar esse limite.

#### Scenario: Mesma forma em linhas diferentes
- **WHEN** `ambiente educacional` está em "Termo livre" no pt e em "Descritores
  correspondentes" no es do CT4
- **THEN** o relato nomeia CT4, as duas linhas e as duas grafias, sem reprovar

#### Scenario: Formas diferentes do mesmo conceito
- **WHEN** `fatores de rendimento escolar` (pt) e `educational environment` (en) designam
  conceitos diferentes
- **THEN** o relatório não os pareia, e a saída diz que a conferência é lexical

#### Scenario: Contagem por faceta e idioma
- **WHEN** a FCT3 pt tem 15 termos em "Termo livre", 1 em "Descritores correspondentes" e a
  célula de "Termos sinônimos ou relacionados" vazia
- **THEN** o relatório traz as duas contagens e a célula vazia

#### Scenario: Acento distingue a forma entre idiomas
- **WHEN** `taxonomia` está em "Descritores correspondentes" no pt e `taxonomía` em "Termo
  livre" no es do CT1
- **THEN** o relatório não os pareia

#### Scenario: Célula com o marcador
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do CT4 traz só o marcador
  "sem equivalente"
- **THEN** o relatório a conta como célula sem equivalente, e não como vazia nem como termo

## ADDED Requirements

### Requirement: Marcador sem equivalente na célula do CT
A gramática SHALL declarar o marcador "sem equivalente", com duas grafias (`—` e `-`), que só
pode ocupar sozinho uma célula de idioma diferente do nativo. O marcador MUST NOT ser lido como termo: não entra no quadro da
faceta, na STR, no registro da validação, na padronização nem na conferência de repetição.
Marcador ao lado de termo, ou na coluna nativa, MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando
o CT, a linha e o idioma.

#### Scenario: Marcador sozinho
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do CT1 traz só o marcador
- **THEN** a leitura aceita a célula, o quadro de FCT1 em `en` não ganha termo, e a STR1 e o
  registro ficam como sem a célula

#### Scenario: Hífen sozinho
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do CT1 traz só `-`
- **THEN** a leitura a trata como a célula com `—`: sem equivalente, sem termo, com a STR1 e
  o registro idênticos

#### Scenario: Hífen dentro de termo
- **WHEN** a célula traz `ensino-aprendizagem`
- **THEN** o termo é lido como termo, e não como marcador

#### Scenario: Marcador com termo
- **WHEN** a célula `es` de "Termo livre" do CT2 traz o marcador e `educacional`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando CT2, a linha e `es`

#### Scenario: Marcador na coluna nativa
- **WHEN** a célula `pt` de "Descritores correspondentes" do CT3 traz o marcador
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando CT3, a linha e `pt`

#### Scenario: Traço diferente do marcador
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do CT1 traz só um traço que
  não é uma das grafias do marcador (por exemplo `--` ou `–`)
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a célula e o marcador
  admitido, e o traço não é lido como termo

#### Scenario: Gramática exibe o marcador
- **WHEN** se executa `python3 -m rsl documentos gramatica`
- **THEN** o contrato do protocolo mostra o marcador, com as duas grafias, e onde ele é
  admitido
