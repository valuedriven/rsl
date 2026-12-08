# Design

## Context

Ver `proposal.md` — Why. A interrupção já acontece em `consulta_pendentes`, que grava o que foi
consultado e levanta `FonteExterna`. O cliente `Rede` guarda em `feitas` cada requisição feita,
e `tematres.chamada` monta a URL sem rede. O registro tem campos do script e do pesquisador, e
o script regrava o arquivo a partir do quadro, preservando os campos conhecidos.

## Goals / Non-Goals

- Goals: produzir o roteiro manual sem nenhuma requisição nova; manter o registro
  rastreável sobre quem consultou; não alterar a regra de parada e de não repetir.
- Non-Goals: importar a resposta do navegador, abrir o navegador, consultar as URLs, tratar a
  falha de `termos validar --gravar` ou de `versoes validar`.

## Decisions

### Gancho na falha, sem exceção nova

`consulta_pendentes` recebe um callback opcional de falha, chamado antes de levantar
`FonteExterna`, com o termo interrompido, as tabelas restantes, o erro e o histórico de
requisições da `Rede`. `cmd_buscar` fornece o callback que grava o manifesto.

Alternativa descartada: fazer `FonteExterna` carregar URL, tarefa e argumento. Exigiria mudar
todos os pontos que a levantam e acoplaria o cliente HTTP ao manifesto. O histórico da `Rede`
já identifica a última requisição, inclusive a pré-checagem, e o callback mantém a consulta
independente da escrita do arquivo.

### Manifesto calculado do plano, não da mensagem

As URLs restantes saem de `pendentes` + `automaticos` + `tematres.chamada`, sem rede. A
requisição interrompida vem do histórico e abre o arquivo; as demais seguem a ordem do quadro e
da tabela de instrumentos. `search` é listado para cada termo/instrumento ainda não consultado;
`suggestDetails` aparece como alternativa condicional, porque só é necessário quando não há
casamento exato.

Alternativa descartada: listar só a URL que falhou. Ela já está na mensagem de erro, e o valor
do arquivo é justamente o que não chegou a ser tentado.

### Arquivo passivo, em `[dados] temporarios`

Markdown `consulta_manual_termos_<AAAAMMDD-HHMMSS>.md`, na pasta de temporários, fora do
controle de versão. O cabeçalho nomeia a causa e, em 403, 429 ou captcha, avisa que a execução
manual só ocorre depois de cessada a restrição. Não há abertura de navegador, nova tentativa nem
requisição.

Alternativa descartada: chave em `[saidas]`. O manifesto não é saída regenerável de uma
execução bem-sucedida; é roteiro de trabalho de uma falha.

### `origem_da_consulta` como campo híbrido

O script grava `"automática"` em toda consulta; o pesquisador grava `"manual"` ao preencher os
campos do script do termo interrompido. Ausente com `consultado_em` é lido como automático
(registro anterior); presente sem `consultado_em` reprova com DADOS, o que impede origem órfã.
A sincronização preserva o campo.

Alternativa descartada: não registrar a origem. O registro afirmaria uma consulta automática
que não existiu, contra a regra de não alucinar.

### Falha ao gravar o manifesto não mascara a original

O manifesto é best-effort: se não puder ser escrito, a mensagem de FONTE_EXTERNA acrescenta a
falha do arquivo e mantém a causa original e o código 7.

## Risks / Trade-offs

- Preenchimento manual dos campos do script pode errar o cálculo de `termo_recomendado` →
  o leitor valida os domínios, o manifesto traz a requisição e o cabeçalho do registro e a
  skill instruem a regra; a conferência do agente continua disponível.
- O campo de origem não prova que o termo foi interrompido → a listagem nomeia a consulta
  manual e a decisão de preencher é do pesquisador; a regra é normativa, não automatizável.
- O manifesto lista URLs de um serviço que pode estar bloqueando → o cabeçalho adverte e o
  comando não as acessa; a execução é ato do pesquisador.

## Migration Plan

Registro existente com `consultado_em` e sem `origem_da_consulta` continua legível como
automático; não há regravação obrigatória. O cabeçalho do registro e o comentário de
`config.toml` passam a citar o campo e a consulta manual. Reverter é remover o campo e o
manifesto; a leitura antiga volta a aceitar o registro.

## Open Questions

Nenhuma que mude as specs, a abordagem ou as tarefas.
