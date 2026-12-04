# Tasks

## 1. Instrumento de medição

- [ ] 1.1 Filtrar `session_message` e `session_part` por `time_created`, e não só a sessão
  (`session_v2`). Nomear no relatório as sessões que cruzam os cortes, que passam a contribuir
  para os intervalos com o que aconteceu em cada um.
- [ ] 1.2 Trocar o argumento posicional por `--antes`, `--depois` e `--descartado`; sem opção,
  imprimir os três blocos rotulados. Calcular mediana, p90 e razões dentro de cada intervalo —
  nunca por subtração de uma execução acumulada.
- [ ] 1.3 Recalcular a linha de base com o script corrigido e substituir a tabela de
  `medicao.md`, retirando a marca de provisório. Registrar no arquivo os dois cortes
  (`2026-12-02T13:25:49Z` e `2026-12-04T07:49:51Z`), o número de sessões criadas no período e o
  de mensagens e passos medidos.
- [ ] 1.4 Demonstrar que o recorte separa: a soma dos três intervalos (antes, descartado,
  depois) reproduz o total medido sem corte nas contagens e nos totais (mensagens, passos,
  tokens, chamadas, minutos de autoteste), e as sessões que cruzam os cortes aparecem nos
  blocos com contagens diferentes. Reprovar é sinal de filtro errado, não de número inesperado.

## 2. Medição depois da semana

- [ ] 2.1 Em `2026-12-11T12:00Z` (`1796990400000` ms) ou depois, rodar `medicao.py --antes`,
  `medicao.py --descartado` e `medicao.py --depois` e guardar as três saídas.
- [ ] 2.2 Comparar tokens por passo, passos por mensagem e p90 de latência com a linha de base
  recalculada; aplicar o critério do D4 (queda de 20%, 20% e 25%). Registrar também as demais
  medidas da tabela, para o caso de uma cair e outra subir, e declarar que o intervalo
  `2026-12-02T13:25:49Z`–`2026-12-04T07:49:51Z` fica fora por ter o teto de 80 passos.
- [ ] 2.3 Registrar a composição do período (sessões, mensagens e assunto) e medir **com e sem**
  as sessões de manutenção identificadas; relatar as duas leituras.
- [ ] 2.4 Conferir no registro se alguma sessão iniciada no período falhou por configuração
  (erro no primeiro passo ou sessão sem passo) e nomeá-la. "Nenhuma" é resultado que se
  verifica, não que se presume.
- [ ] 2.5 Registrar o resultado no relato da change: critério atingido ou não, com os números dos
  dois períodos medidos e do intervalo descartado, e a decisão do pesquisador sobre o perfil.

## Workflow follow-up

- Arquivar esta change junto da `reduzir-contexto-e-latencia`, depois da revisão do
  pesquisador; `skip_specs: true`, então o arquivamento não altera spec.
- Se o critério não for atingido, abrir change próprio para o ajuste de perfil — esta change
  entrega a medição e a decisão registrada, não o ajuste.
- A pendência do vazamento de diretório temporário em `src/rsl/autoteste/avaliacao.py:885`
  continua na change de comportamento da CLI, não aqui.
