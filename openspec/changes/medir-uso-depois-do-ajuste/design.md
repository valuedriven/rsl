# Design

## Context

A configuração do projeto entrou em vigor em `2026-12-02T13:25:49Z` (`1796217949899` ms), no
primeiro `config.updated` do projeto no log do OpenCode — não em `12:00Z`, como a versão
anterior deste documento supunha. A linha de base anterior está em `medicao.md`. O script que a
produziu filtra sessões por `session_v2.time_created` e não tem modo para o período posterior;
por isso a comparação ficou sem instrumento.

Em `2026-12-04T07:49:51Z` (`1796370591094` ms) o teto de 80 passos do agente `build` foi
removido do `opencode.jsonc`, fora desta change. O intervalo entre os dois cortes fica fora da
comparação: nele vale o teto para as mensagens iniciadas no intervalo, e o p90 e o máximo ficam
censurados em 80 — truncamento não é economia. A comparação passa a ser entre a linha de base e
o período sem teto, ambos sem o limite.

Nada aqui altera comportamento dos scripts do projeto: `medicao.py` é script de análise da
change, fora de `src/rsl/`, e o `.openspec.yaml` declara `skip_specs: true`.

## Goals / Non-Goals

**Goals:**

- Um script que meça a linha de base e o período posterior em separado, com o mesmo
  procedimento, e que se repita.
- Uma linha de base recalculada e uma comparação com critério de aceite declarado.

**Non-Goals:**

- Mudar a configuração, o método, as skills ou o protocolo.
- Explicar a variação de custo por modelo ou por tarefa; a medição é agregada.

## Decisions

### D1. O recorte é a mensagem, não a sessão

Cada mensagem de `session_message` e cada parte de `session_part` entra no período pelo seu
próprio `time_created`: antes do primeiro corte na linha de base, entre os dois no intervalo
descartado, a partir do segundo no período novo. A sessão que cruza um corte contribui para os
períodos com o que de fato aconteceu em cada um; ela é **nomeada** no relato, e a contagem de
sessões é declarada como "sessões criadas no período", não como "sessões medidas".

Por que não excluir a sessão que cruza: descartá-la joga fora dezenas de passos legítimos e
torna o recorte dependente de um acidente de calendário; atribuir por data usa a informação
que existe.

### D2. Dois períodos medidos, um intervalo descartado

`--antes` mede só o que é anterior ao primeiro corte; `--depois`, só o que é posterior ao
segundo; sem opção, o script imprime os blocos antes, descartado e depois, cada um com o seu
rótulo. Mediana, p90 e razões são calculadas **dentro** de cada período. Subtrair uma execução
acumulada da outra não funciona: mediana e p90 não são subtraíveis, e foi essa a instrução
errada da versão anterior.

### D3. A linha de base é recalculada

A tabela atual de `medicao.md` foi produzida pelo filtro por sessão e fica marcada como
provisória. A tarefa 1.3 substitui os valores pelos do script corrigido; a partir daí a tabela
é a única linha de base válida, e a comparação usa só ela. A ordem importa: recalcular antes de
medir o período novo, para que os dois lados usem o mesmo procedimento.

### D4. Critério de aceite e janela

Janela: de `2026-12-04T07:49:51Z` a `2026-12-11T12:00Z` (`1796990400000` ms), uma semana de uso
do perfil `equilibrio` sem teto de passos. Aceite: passos por mensagem e tokens por passo caem
ao menos 20%, o p90 de latência cai ao menos 25% e nenhuma sessão iniciada no período falha por
configuração.

O intervalo de `2026-12-02T13:25:49Z` a `2026-12-04T07:49:51Z` não entra em nenhum dos lados:
ele tem o perfil com teto, condição diferente da linha de base e do período medido. A soma dos
três intervalos reproduz o total (tarefa 1.4).

A janela contém o trabalho de manutenção desta própria change, que não é uso típico do projeto.
Por isso o relato traz a composição do período e a medição **com e sem** as sessões de
manutenção identificadas; excluir uma sessão é decisão do pesquisador, não do script.

### D5. Falha do critério não é falha da change

Se o critério não for atingido, o resultado é registrado como está e a decisão — manter o
perfil, trocar para `rapido`/`economico` ou rever o desenho — vai ao pesquisador. A change
entrega a medição, não o resultado desejado.

## Risks / Trade-offs

- **Amostra de uma semana ser pequena** → o relato declara o número de mensagens e passos de
  cada período; com menos de ~30 mensagens no período novo, a conclusão é indicativa, não
  teste.
- **O trabalho desta change contaminar o período** → medir com e sem as sessões de manutenção e
  relatar as duas leituras (D4).
- **O banco do OpenCode mudar de esquema** → o script falha ao ler; a correção é no script, e a
  linha de base é lida do mesmo banco, então os dois lados quebram juntos.

## Migration Plan

1. Corrigir `medicao.py` e demonstrar que os três intervalos somam o total (tarefa 1.4).
2. Recalcular a linha de base e substituir a tabela de `medicao.md`.
3. Em `2026-12-11T12:00Z` ou depois, medir o período novo, contando o intervalo descartado à
   parte, e comparar.
4. Registrar o resultado e a decisão; arquivar esta change junto da
   `reduzir-contexto-e-latencia`.

Reversão: nada em `src/rsl/` é tocado; descartar a pasta da change desfaz o trabalho.

## Open Questions

- Se o critério falhar, qual perfil adotar? Depende do resultado; decide o pesquisador.
