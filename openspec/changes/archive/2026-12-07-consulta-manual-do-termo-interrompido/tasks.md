# Tasks

## 1. Manifesto das requisições restantes

- [x] 1.1 Abrir em `consulta_pendentes` um gancho opcional de falha, chamado antes de levantar
  `FonteExterna`, com o termo interrompido, as tabelas restantes, o erro e o histórico de
  requisições; `cmd_buscar` passa o gancho. Verificar: caso do autoteste em que a terceira
  consulta falha, o gancho recebe o termo, as tabelas restantes e a última requisição, e
  nenhuma requisição nova é feita.
- [x] 1.2 Montar o manifesto sem rede: requisição interrompida primeiro, `search` para cada
  termo/instrumento restante, `suggestDetails` como alternativa, com termo, faceta, idioma,
  instrumento, tarefa e URL. Verificar: caso que confere a URL que falhou, os termos restantes,
  a ordem do quadro e da tabela, a ausência dos termos já gravados e a alternativa de prefixo.
- [x] 1.3 Gravar o manifesto em `[dados] temporarios`, com data e hora no nome, cabeçalho com
  causa, contagens e aviso de 403/429/captcha; falha de escrita não mascara a FONTE_EXTERNA.
  Verificar: caso do arquivo gravado, caso de sucesso sem arquivo e caso de pasta sem permissão
  com código 7 nomeando a causa original e a falha do manifesto.
- [x] 1.4 Cobrir no autoteste a falha no terceiro termo, o bloqueio/limite, a ausência de
  manifesto sem `--gravar`, a ausência de manifesto em `termos validar --gravar` e
  `versoes validar`, e a contraprova com o gancho desligado. Verificar: `PYTHONPATH=src python3
  -m rsl autoteste executar` verde e os casos novos reprovando quando a regra é desligada.
- [x] 1.5 Documentar o manifesto no `README.md` e na skill
  `estabelecer-controle-terminologico`: pasta, nome, conteúdo, o que ele não faz e o aviso de
  bloqueio/limite. Verificar: os caminhos e o comando citados batem com o código, e
  `PYTHONPATH=src python3 -m rsl documentos validar` termina OK.

## 2. Origem da consulta no registro

- [x] 2.1 Acrescentar `origem_da_consulta` ao esquema do registro, depois de `consultado_em`;
  o script grava `"automática"` em toda consulta e a sincronização preserva o campo.
  Verificar: ida e volta do TOML com a ordem dos campos e a preservação na sincronização.
- [x] 2.2 Validar o domínio: `"automática"`, `"manual"` ou vazio/ausente; presença sem
  `consultado_em` reprova com DADOS; ausência com `consultado_em` é lida como automática; valor
  fora do domínio reprova nomeando a tabela. Verificar: casos com TOML construído para cada
  situação, inclusive o layout anterior.
- [x] 2.3 Fechar o caminho manual: o pesquisador preenche os campos do script do termo
  interrompido com `origem_da_consulta = "manual"`, o termo fica congelado, o `termos buscar
  --gravar` não o reconsulta, a listagem nomeia "consulta manual" e o `termos validar --gravar`
  aplica `termo_adotado` e `aceite_ReT`. Verificar: fluxo do autoteste com termo manual e ação
  sobre o quadro.
- [x] 2.4 Atualizar o cabeçalho do registro, o comentário de `config.toml` e a skill com o novo
  campo e com a reconsulta, que apaga também `origem_da_consulta`. Verificar: leitura dos
  textos e `PYTHONPATH=src python3 -m rsl documentos validar` OK.
- [x] 2.5 Cobrir no autoteste o domínio, a origem órfã, o layout anterior, a sincronização, o
  congelamento, a listagem e a ação sobre o quadro, com a contraprova da validação desligada.
  Verificar: o bloco de validação do autoteste passa.

## 3. Integração e fecho

- [x] 3.1 Provar o fluxo ponta a ponta numa cópia em memória: falha no terceiro termo, manifesto
  gravado, dois termos registrados, preenchimento manual do terceiro com a origem, e
  `termos validar --gravar` aplicando a adoção sem reconsultar o termo manual. Verificar: caso
  de integração do autoteste.
- [x] 3.2 Rodar `PYTHONPATH=src python3 -m rsl autoteste executar`, `PYTHONPATH=src python3 -m rsl
  documentos validar` e `openspec validate "consulta-manual-do-termo-interrompido" --strict`.
  Verificar: saída OK nos três, sem caso não executado no bloco de validação.
  - Aceito com PARCIAL (decisão do pesquisador, 2026-12-07): `autoteste executar` não teve
    falha; os 6 casos não executados são de "leitura da execução de retorno zero" (nenhuma base
    com execução da executada e de expressão derivável), bloco alheio a esta change e
    dependente do M3/E2. O bloco de validação rodou inteiro; `documentos validar` e `openspec
    validate --strict` terminaram OK.

## Workflow follow-up

- Arquivar a change depois da revisão e da verificação.
- Conferir o resultado arquivado em `openspec/specs/validacao-terminologica/spec.md`.
