# Medição de uso e latência

Consulta repetível da linha de base e da comparação depois de uma semana de uso do perfil
`equilibrio`. O número é calculado pelo script, nunca transcrito de conversa.

## Fonte e recorte

- Fonte: `~/.local/share/opencode/opencode.db`, aberta em modo somente leitura.
- Projeto: `28279107ce036208d196dc8683e717f1e7e6a25b` (pasta deste repositório).
- Cortes: `2026-12-02T13:25:49Z` (`1796217949899` ms), primeiro `config.updated` do projeto no
  log do OpenCode, e `2026-12-04T07:49:51Z` (`1796370591094` ms), remoção do teto de 80 passos.
  `--antes` mede o que é anterior ao primeiro; `--descartado`, o intervalo entre os dois;
  `--depois`, o que é posterior ao segundo.
- Unidade do recorte: **mensagem e parte**, pelo próprio `time_created`, não a sessão. A sessão
  que cruza um corte contribui para os intervalos; ela é nomeada no relato.
- O intervalo descartado tem o perfil com teto: para as mensagens iniciadas nele, p90 e máximo
  de passos por mensagem ficam censurados em 80, e truncamento não é economia. Ele fica fora da
  comparação.
- Passo de modelo: mensagem de tipo `assistant` em `session_message`; tokens e tempos vêm do
  `data` dela. Saída de ferramenta: `content` das partes de tipo `tool`.

## Como repetir

```bash
python3 openspec/changes/medir-uso-depois-do-ajuste/medicao.py               # os três intervalos
python3 openspec/changes/medir-uso-depois-do-ajuste/medicao.py --antes       # linha de base
python3 openspec/changes/medir-uso-depois-do-ajuste/medicao.py --descartado  # intervalo com teto
python3 openspec/changes/medir-uso-depois-do-ajuste/medicao.py --depois      # período novo
```

Cada bloco traz as suas próprias medidas; mediana e p90 são calculadas dentro do período. Não
subtrair um bloco do outro.

Enquanto as tarefas 1.1 e 1.2 não estiverem feitas, o script ainda é o antigo: aceita só um
corte em milissegundos e filtra sessão, não mensagem — os comandos acima descrevem o alvo, e a
tabela abaixo continua provisória.

## Linha de base — provisória

Tabela produzida pela **primeira** versão do script, que filtrava sessão pelo corte e usava o
corte antigo (`2026-12-02T12:00Z`). Fica aqui até a tarefa 1.3, que recalcula com o filtro por
mensagem e o corte corrigido (`2026-12-02T13:25:49Z`) e substitui os valores. Não usar para a
comparação antes disso.

| Medida | Valor |
| --- | ---: |
| Sessões | 73 |
| Mensagens do usuário | 215 |
| Passos de modelo | 7.703 |
| Tokens de entrada | 23.537.785 |
| Cache lido | 1.213.982.848 |
| Tokens de saída | 2.477.669 |
| Tokens de raciocínio | 3.731.632 |
| Tokens por passo | 160.654 |
| Passos por mensagem | 35,8 |
| TTFT mediano | 3,10 s |
| Latência total mediana | 7,83 s |
| Latência total p90 | 31,18 s |
| Passos com contexto acima de 200k | 2.380 |
| Passos acima de 60 s | 314 |
| Passos acima de 120 s | 117 |
| Saída de ferramenta | 17,60 MB em 6.250 chamadas |
| Leituras de arquivo (truncadas) | 753 (311) |
| `projeto autoteste`: execuções | 195 |
| `projeto autoteste`: tempo | 239,5 min |

A revisão exploratória do change anterior citou 7.574 passos e 182 execuções de autoteste; a
diferença é de recorte e de regex, não de comportamento. Depois da tarefa 1.3, a tabela acima
deixa de valer e a comparação usa só a recalculada.

## Critério de aceite

Passos por mensagem e tokens por passo caem ao menos 20%, o p90 de latência cai ao menos 25% e
nenhuma sessão iniciada no período falha por configuração (tarefa 2.2).

## Verificação de integração

A comparação de códigos de saída dos comandos (tarefa 6.1) ficou em
`../archive/2026-12-02-reduzir-contexto-e-latencia/verificacao.md`.
