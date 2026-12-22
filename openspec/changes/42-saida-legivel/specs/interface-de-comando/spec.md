## MODIFIED Requirements

### Requirement: Forma textual dos blocos de achados
Na forma textual de `protocolo validar` e de `buscas validar`, cada bloco de achados (RELATOS e
PROBLEMAS) SHALL:
- listar primeiro os achados sem base e depois os de cada base, sob um cabeçalho com a sigla,
  na ordem das bases do protocolo, sem repetir a sigla no texto de cada achado;
- em cada grupo, listar os achados que pedem ação antes dos que são só medida;
- quebrar com recuo, sem cortar texto, a linha que passar da largura configurada
  (`apresentacao-da-saida`).

A forma textual MUST NOT omitir achado nem alterar o código de saída; o achado só de medida
sai com `--verbose` (`apresentacao-da-saida`). Com `--json`, cada achado SHALL sair com o
texto integral, com a sigla da base, como antes desta forma.

#### Scenario: Agrupamento por base
- **WHEN** `buscas validar --verbose` relata o teto e a cobertura da WoS e da Scopus
- **THEN** a saída traz um cabeçalho `wos` e um `scopus`, e nenhum achado sob eles começa
  pela sigla

#### Scenario: Ação antes da medida
- **WHEN** uma base tem uma sondagem de sintaxe sem elemento e o relato da cobertura, e se
  executa `buscas validar --verbose`
- **THEN** o relato da sondagem vem antes do relato da cobertura no grupo da base

#### Scenario: Linha longa
- **WHEN** um achado tem 180 caracteres e a largura é 80
- **THEN** a forma textual o mostra em mais de uma linha, nenhuma com mais de 80 caracteres,
  e o texto completo é recuperável juntando as linhas

#### Scenario: JSON com texto integral
- **WHEN** se executa `buscas validar --json`
- **THEN** cada relato da WoS sai com o texto integral, começando por `wos:`

### Requirement: Ação corretiva em toda reprovação
Todo subcomando que termina com código diferente de OK SHALL imprimir, depois do bloco
`RESUMO` e imediatamente antes da linha do código de saída, o bloco `AÇÕES CORRETIVAS`, com ao
menos uma ação. Cada ação SHALL dizer o que corrigir (arquivo, chave ou elemento) e, havendo
comando que corrija ou confira, o comando completo. Ação repetida SHALL sair uma vez só, na
ordem em que aparece, e sem corte de texto; a linha longa se quebra na largura configurada.
Saída OK MUST NOT trazer o bloco, e o bloco MUST NOT alterar o código de saída.

#### Scenario: Ensaio com diferença
- **WHEN** `protocolo gerar` sem `--gravar` encontra o protocolo legível defasado
- **THEN** o bloco traz `python3 -m rsl protocolo gerar --gravar`, e a última linha é a do
  código REPROVADO

#### Scenario: Reprovação por exceção
- **WHEN** um comando é interrompido por condição de aceite não satisfeita
- **THEN** a mensagem do problema é seguida do `RESUMO` e do bloco, com a ação daquele problema

#### Scenario: Mesma ação para vários problemas
- **WHEN** três problemas da mesma base pedem a mesma ação
- **THEN** o bloco a traz uma vez

#### Scenario: Comando aprovado
- **WHEN** `protocolo validar` termina OK com relatos
- **THEN** a saída não traz o bloco `AÇÕES CORRETIVAS`

#### Scenario: Configuração inválida com ação
- **WHEN** o `config.toml` tem chave fora do esquema
- **THEN** a saída termina CONFIGURACAO, e o bloco nomeia a chave e o arquivo a corrigir

#### Scenario: Fonte externa com ação
- **WHEN** um comando termina FONTE_EXTERNA porque o Zotero está fechado
- **THEN** o bloco diz para abrir o Zotero ou repetir com `--copia`, e que a execução é do
  pesquisador

#### Scenario: Autoteste parcial com ação
- **WHEN** `projeto validar --autoteste --grupo CHAVE` termina PARCIAL
- **THEN** o bloco traz o comando do autoteste completo

### Requirement: Ações corretivas em JSON
Com `--json`, o documento do subcomando que termina com código diferente de OK SHALL trazer o
campo `acoes`, lista não vazia com os mesmos textos da forma textual, e o bloco MUST NOT sair
no stdout fora do documento.

#### Scenario: Reprovação em JSON
- **WHEN** `protocolo validar --json` reprova
- **THEN** o stdout é um documento JSON válido, e `acoes` traz as ações da forma textual

#### Scenario: Dados ausentes em JSON
- **WHEN** `expressoes contar --json` termina DADOS
- **THEN** o documento traz `acoes`, não vazia, com as mesmas ações da forma textual

### Requirement: Autoteste prova a ação corretiva
O autoteste SHALL falhar, nomeando o ponto do código, quando um subcomando puder terminar com
código diferente de OK sem declarar ação, e SHALL provar que essa conferência reprova o
defeito injetado.

#### Scenario: Reprovação sem ação
- **WHEN** o autoteste injeta um comando que termina REPROVADO sem ação
- **THEN** o caso acusa o defeito; com a conferência desligada, o caso falha

#### Scenario: Dados ausentes sem ação
- **WHEN** o autoteste injeta um comando que termina DADOS sem ação
- **THEN** o caso acusa o defeito
