# apresentacao-da-saida Specification

## Purpose
TBD - created by archiving change 42-saida-legivel. Update Purpose after archive.

## Requirements

### Requirement: Largura máxima da linha
Na forma textual, toda linha que um subcomando imprime, no stdout ou no stderr, inclusive a
ajuda (`-h`) e a mensagem de erro de uso, MUST NOT passar da largura configurada. O documento
`--json` e os arquivos gravados MUST NOT ser quebrados.

#### Scenario: Ajuda na largura
- **WHEN** se executa `python3 -m rsl buscas importar -h`
- **THEN** nenhuma linha da ajuda passa da largura configurada

#### Scenario: JSON sem quebra
- **WHEN** se executa `protocolo validar --json`
- **THEN** o stdout é um documento JSON válido, com cada texto integral numa só cadeia

### Requirement: Quebra sem perda de texto
A linha mais longa que a largura SHALL ser quebrada entre palavras, sem cortar nem descartar
texto, e a continuação SHALL ter recuo maior que o da linha de origem. A única exceção é a
linha formada por uma só palavra mais longa que a largura, como um caminho, que sai inteira.

#### Scenario: Linha longa quebrada
- **WHEN** um relato tem 180 caracteres e a largura é 80
- **THEN** ele sai em mais de uma linha, nenhuma com mais de 80 caracteres, a continuação
  com recuo maior, e o texto completo é recuperável juntando as linhas

#### Scenario: Palavra indivisível
- **WHEN** um caminho sem espaço tem 95 caracteres e a largura é 80
- **THEN** o caminho sai inteiro numa linha própria, sem corte

### Requirement: Largura configurável
A largura SHALL vir de `[apresentacao] largura` do `config.toml`, inteiro de 40 a 200; a
chave ausente vale 80. Valor fora do domínio ou de outro tipo MUST terminar CONFIGURACAO,
nomeando a chave. Quando a configuração não pôde ser lida, a mensagem desse erro, a ajuda e
o erro de uso SHALL usar 80. `projeto mostrar --configuracao` SHALL exibir a largura em uso
e a origem dela.

#### Scenario: Largura padrão
- **WHEN** o `config.toml` não tem a seção `[apresentacao]`
- **THEN** nenhuma linha da saída passa de 80 caracteres

#### Scenario: Largura configurada
- **WHEN** `[apresentacao] largura = 100`, numa cópia, e um relato tem 95 caracteres
- **THEN** o relato sai numa linha só

#### Scenario: Largura fora do domínio
- **WHEN** `[apresentacao] largura = 20`
- **THEN** o subcomando termina CONFIGURACAO, e a mensagem nomeia `[apresentacao] largura`

### Requirement: Fecho da saída
A forma textual de todo subcomando SHALL terminar, nesta ordem: o bloco `RESUMO`; em código
diferente de OK, o bloco `AÇÕES CORRETIVAS`; em código diferente de OK, a linha do código.
Nada SHALL ser impresso depois da linha do código. A saída de USO por argumento inválido
SHALL trazer a mensagem do erro e o fecho, com a ação de consultar a ajuda do comando.

#### Scenario: Comando aprovado
- **WHEN** `buscas validar` termina OK
- **THEN** a última parte da saída é o bloco `RESUMO`, sem `AÇÕES CORRETIVAS` e sem linha
  de código

#### Scenario: Comando reprovado
- **WHEN** `protocolo gerar` sem `--gravar` encontra o protocolo legível defasado
- **THEN** a saída termina com `RESUMO`, `AÇÕES CORRETIVAS` e a linha do código REPROVADO,
  nesta ordem

#### Scenario: Erro de uso
- **WHEN** se executa `python3 -m rsl indicadores medir`
- **THEN** a saída termina com `RESUMO`, `AÇÕES CORRETIVAS` com `python3 -m rsl indicadores
  medir -h` e a linha do código USO

### Requirement: Conteúdo do resumo
O `RESUMO` SHALL ter de uma a cinco linhas e dizer o desfecho: o que foi conferido, gerado
ou medido, as contagens que o sustentam e, no comando que aceita `--gravar`, se gravou e o
quê.

#### Scenario: Ensaio sem gravação
- **WHEN** `buscas gerar --base wos` roda sem `--gravar`
- **THEN** o `RESUMO` diz que nada foi gravado

#### Scenario: Contagem no resumo
- **WHEN** `buscas validar` termina OK
- **THEN** o `RESUMO` traz de uma a cinco linhas, com o número de bases conferidas

### Requirement: Resumo em JSON
Com `--json`, o documento SHALL trazer o campo `resumo`, lista com as linhas do bloco
`RESUMO` da forma textual, e o bloco MUST NOT sair no stdout fora do documento.

#### Scenario: Resumo no documento
- **WHEN** se executa `buscas validar --json`
- **THEN** o stdout é um documento JSON válido, e `resumo` traz as linhas do `RESUMO` da
  forma textual

### Requirement: Saída enxuta e verbosa
Todo subcomando SHALL aceitar `--verbose`, com qualquer atributo, e sem ela SHALL imprimir a
saída enxuta. A saída enxuta SHALL trazer os problemas, os achados que pedem ação, as
mensagens de erro e o fecho, e MUST NOT trazer achado só de medida, item aprovado ou sem
mudança listado um a um, tabela de conferência nem caminho de fonte. `--verbose` SHALL
acrescentar esses elementos, sem retirar nenhum da saída enxuta.

#### Scenario: Medida só no verboso
- **WHEN** `buscas validar` relata o teto e a cobertura da WoS, sem problema
- **THEN** sem `--verbose` a saída não traz esses relatos, e com `--verbose` traz

#### Scenario: Itens sem mudança
- **WHEN** `indicadores medir --recuperacao` confere 40 execuções sem mudança
- **THEN** sem `--verbose` as execuções não são listadas uma a uma e o `RESUMO` traz a
  contagem; com `--verbose`, cada uma é listada

#### Scenario: Problema nos dois modos
- **WHEN** `protocolo validar` encontra um problema
- **THEN** o problema aparece com e sem `--verbose`, e o código de saída é o mesmo

#### Scenario: Verboso em qualquer comando
- **WHEN** se executa `python3 -m rsl projeto validar --tudo --sem-autoteste --verbose`
- **THEN** o comando é aceito, e não termina USO

### Requirement: Modo sem efeito no resultado
O modo, enxuto ou verboso, MUST NOT alterar o código de saída, o `RESUMO`, as ações, os
arquivos gravados nem o documento `--json`. Em `mostrar`, a vista pedida é o objeto do
comando e sai inteira nos dois modos. No autoteste e em `projeto avaliar`, `--detalhado`
implica `--verbose`.

#### Scenario: Mesmo resultado nos dois modos
- **WHEN** `projeto avaliar` roda com e sem `--verbose`
- **THEN** o código de saída, o `RESUMO` e as ações são os mesmos

#### Scenario: Vista do panorama inteira
- **WHEN** se executa `projeto mostrar --etapas` sem `--verbose`
- **THEN** a vista de etapas sai inteira

### Requirement: Autoteste prova a apresentação
O autoteste SHALL falhar, nomeando o comando ou o ponto do código, quando um subcomando não
aceitar `--verbose`, quando puder terminar sem declarar o `RESUMO` ou quando uma linha da
forma textual passar da largura fora da exceção da palavra indivisível. SHALL provar que
cada uma dessas conferências reprova o defeito injetado.

#### Scenario: Resumo omitido
- **WHEN** o autoteste injeta, numa cópia, um subcomando que termina sem declarar o `RESUMO`
- **THEN** o autoteste falha, nomeando o subcomando

#### Scenario: Linha acima da largura
- **WHEN** o autoteste injeta uma impressão que escapa da quebra, com linha de 120
  caracteres em largura 80
- **THEN** o autoteste falha, nomeando a linha
