# Tasks

## 1. Configuração

- [x] 1.1 Acrescentar `[termos] pausa` ao `config.toml` e ao esquema, com validação de número
  finito não negativo e mensagem que nomeia a chave; exibir o valor em `configuracao mostrar`.
  Verificar: `PYTHONPATH=src python3 -m rsl configuracao mostrar` mostra a pausa, e uma
  configuração com `pausa = -1` ou texto reprova com CONFIGURACAO.
- [x] 1.2 Cobrir no autoteste a chave ausente, negativa, não numérica e o valor zero, com o
  controle do valor válido. Verificar: o bloco de configuração do autoteste passa e os casos
  novos reprovam quando a validação é desligada.

## 2. Cliente TemaTres

- [x] 2.1 Ler a pausa da configuração em todos os comandos que consultam o TemaTres
  (`termos buscar`, `termos validar`, `termos sugerir` e `versoes validar`), mantendo zero no
  cliente injetado pelo autoteste. Verificar: caso do autoteste que confere a pausa vinda da
  configuração e zero com cliente injetado.
- [x] 2.2 Documentar a chave no `README.md` e na skill
  `estabelecer-controle-terminologico`, e atualizar a descrição de `PAUSA` em
  `tematres.py`. Verificar: os textos citam `[termos] pausa`, o padrão 1,0 s e que o valor não
  muda a regra de uma requisição por vez.

## 3. Fecho

- [x] 3.1 Rodar `PYTHONPATH=src python3 -m rsl autoteste executar`,
  `PYTHONPATH=src python3 -m rsl documentos validar` e
  `openspec validate "pausa-configuravel" --strict`. Verificar: saída OK nos três.

## Workflow follow-up

- Arquivar a change depois da revisão e da verificação.

## Resultado da verificação

Verificação numa cópia limpa do HEAD com só as alterações desta change, porque a árvore de
trabalho principal tem alterações não commitadas em `data/validacao_terminologica.toml` e
`docs/protocolo_busca.md` que já reprovam `documentos validar` (flexão de `teacher training`
e `design instrucional`, FCT2 do ERIC e `procedimento.md` defasado).

- `autoteste executar`: 2084 casos executados, todos com o resultado esperado; PARCIAL por 6
  casos não executados, por dado ausente na cópia (`leitura da execução de retorno zero`:
  nenhuma base com execução da executada e de expressão derivável). Nenhuma falha.
- `documentos validar`: OK na cópia, depois de regenerar os `buscas/*/procedimento.md` que já
  estavam defasados no HEAD. A regeneração foi feita só na cópia de verificação.
- `openspec validate "pausa-configuravel" --strict`: mudança válida.

Depois das sugestões da verificação, o cenário `Valor inválido` foi alinhado às duas formas
da mensagem e o grupo de rede ganhou o caso direto de `pausa = 0`. O grupo `cliente TemaTres,
precedência e rede` foi reexecutado: 8 casos, nenhuma falha. O autoteste completo não foi
repetido; desde a execução anterior, a mudança é só de teste e de redação da spec.
