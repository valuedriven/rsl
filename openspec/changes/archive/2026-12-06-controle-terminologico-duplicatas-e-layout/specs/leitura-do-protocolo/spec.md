# Spec Delta

## MODIFIED Requirements

### Requirement: Termo em uma única linha do CT
O mesmo termo, comparado na forma normalizada, MUST NOT constar mais de uma vez da mesma
célula nem de mais de uma linha do mesmo CT no mesmo idioma. A mesma forma MUST NOT constar
também de mais de um idioma do mesmo CT, comparada com o acento preservado. A duplicata MUST
reprovar em `--conferir`, nomeando a faceta, o idioma ou os idiomas, o termo e a célula ou as
células. A definição de duplicata e a precedência da remoção são as dos requisitos "Duplicata
no CT" e "Precedência e remoção da duplicata", de `validacao-terminologica`; `--conferir` só
reprova, sem escolher sobrevivente.

#### Scenario: Termo livre e descritor ao mesmo tempo
- **WHEN** `ontology` consta das linhas "Termo livre" e "Descritores correspondentes" do CT1,
  em `en`
- **THEN** `--conferir` reprova, nomeando FCT1, `en`, `ontology` e as duas linhas

#### Scenario: Termo repetido na mesma célula
- **WHEN** a célula "Termo livre" do CT1 em pt traz `ontologia, Ontologia`
- **THEN** `--conferir` reprova, nomeando FCT1, `pt`, `ontologia` e a linha "Termo livre"

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `educacional` consta da linha "Termo livre" do CT2 em `pt` e em `es`
- **THEN** `--conferir` reprova, nomeando CT2, `educacional` e as duas células

#### Scenario: Mesma forma em linhas diferentes entre idiomas
- **WHEN** `ambiente educacional` está em "Termo livre" no `pt` e em "Descritores
  correspondentes" no `es` do CT4
- **THEN** `--conferir` reprova, nomeando CT4, a forma e as duas células

#### Scenario: Acento distingue a forma
- **WHEN** `taxonomia` está no `pt` e `taxonomía` no `es` do mesmo CT
- **THEN** `--conferir` não reprova por duplicata

### Requirement: Conferência estrutural entre idiomas do quadro
`documentos validar` SHALL relatar, sem reprovar, por faceta e idioma, a contagem de termos
em cada linha, de células vazias e de células com o marcador "sem equivalente". A mesma forma
em idiomas diferentes do mesmo CT SHALL ser tratada como duplicata pelo requisito "Termo em
uma única linha do CT", e não por este relato. A conferência é lexical: MUST NOT parear
formas diferentes que designem o mesmo conceito, e a saída MUST declarar esse limite.

#### Scenario: Mesma forma em linhas diferentes
- **WHEN** `ambiente educacional` está em "Termo livre" no pt e em "Descritores
  correspondentes" no es do CT4
- **THEN** `--conferir` reprova pelo requisito de duplicata, e o relato estrutural não a
  conta como forma entre idiomas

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

### Requirement: Autoteste prova as reprovações do controle terminológico
`autoteste executar` SHALL injetar, numa cópia em memória, cada defeito de forma e de
coerência do controle terminológico: título fora da forma, número divergente, duas facetas,
forma antiga, primeira célula do cabeçalho fora da forma, rótulo desconhecido, termo em duas
linhas, termo repetido entre idiomas, termo fora da linha esperada com e sem planilha, termo
de "Termos sinônimos ou relacionados" ausente da STR. Defeito não reprovado, ou reprovado com
outro código, MUST fazer o autoteste falhar.

#### Scenario: Conferência cruzada que não reprova
- **WHEN** o autoteste move, numa cópia, um termo sem decisão para "Descritores
  correspondentes" e `--conferir` não reprova
- **THEN** `autoteste executar` falha, nomeando o defeito

#### Scenario: Duplicata entre idiomas não reprovada
- **WHEN** o autoteste põe a mesma forma em dois idiomas do mesmo CT numa cópia e `--conferir`
  não reprova
- **THEN** `autoteste executar` falha, nomeando o defeito

#### Scenario: Forma antiga ignorada
- **WHEN** o autoteste troca, numa cópia, um título CT pelo cabeçalho antigo e a leitura não
  sai com PROTOCOLO_ILEGIVEL
- **THEN** `autoteste executar` falha, nomeando o defeito e o código obtido

#### Scenario: Sinônimo ausente da STR
- **WHEN** o autoteste retira da cópia da STR1 um termo que está na linha "Termos sinônimos
  ou relacionados" do CT1 e `documentos validar` não reprova
- **THEN** `autoteste executar` falha, nomeando o defeito
