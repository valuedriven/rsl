# Design

## Context

O cliente TemaTres faz uma requisição por vez e, por AGENTS.md §9, para na primeira falha de
fonte externa, sem nova tentativa. A change arquivada `2026-12-07-pausa-configuravel` tornou a
pausa configurável para reduzir os resets intermitentes, e deixou a nova tentativa fora de
escopo. Os resets continuaram: em 2026-12-08, duas execuções seguidas de `termos buscar
--gravar` pararam com `URLError(ConnectionResetError(104, 'Connection reset by peer'))` em
`search` no endereço espanhol da UNESCO, cada uma num termo diferente, e a URL que falhou
respondeu 200 com JSON válido logo depois, pelo navegador, pelo `curl` e pelo próprio
`http.requisicao` (uma requisição de cada, 4,4 s no Python, sem reaproveitar conexão).

O serviço responde por trás do Cloudflare (`server: cloudflare`, HTTP/2). O reset TCP não é a
forma pela qual o Cloudflare sinaliza bloqueio ou limite — estes vêm como HTTP 403, 429 ou
página de desafio, que o cliente já reconhece. A causa exata do reset não foi verificada; são
hipóteses compatíveis com o observado: instabilidade transitória na borda ou na origem, rota
de rede (o endereço resolve para IPv6) e o custo de um handshake TLS novo por requisição.

## Goals / Non-Goals

**Goals:**
- Absorver o reset transitório sem intervenção, sem aumentar a carga sobre o serviço de forma
  relevante e sem tocar na parada imediata diante de bloqueio, limite, erro do servidor ou
  captcha.
- Manter a classificação por construção: só o que o cliente HTTP marca como transitório pode
  ser repetido; o resto continua `FonteExterna` simples.

**Non-Goals:**
- Conexão persistente: reduziria handshakes, mas exige trocar `urllib` por `http.client`,
  tratar redirecionamento e conexão ociosa encerrada pelo servidor; fica para outra change se
  a nova tentativa não bastar.
- Nova tentativa nos clientes de metadados e do Zotero, que têm política própria.
- Nova tentativa em 5xx: no Cloudflare, 503 pode ser limite ou manutenção; continua parando.

## Decisions

**D1. Classificação no cliente HTTP, repetição na rede.**
`http.requisicao` levanta `FonteTransitoria` (subclasse de `FonteExterna`) só para
`ConnectionResetError` (inclui `RemoteDisconnected`), `ConnectionAbortedError`,
`BrokenPipeError`, `TimeoutError`, `http.client.IncompleteRead`, `ssl.SSLEOFError` e
`ssl.SSLZeroReturnError`, diretos ou como `reason` de `URLError`. DNS, conexão recusada e
erro de certificado ficam fora: indicam configuração ou indisponibilidade, não interrupção
de uma conexão que estava funcionando. Quem não conhece a subclasse continua tratando a falha
como `FonteExterna`, sem mudança.

**D2. A repetição é da `Rede`, a única que conhece a pausa e a configuração.**
`Rede._requisicao` repete a mesma chamada, no mesmo endereço, só diante de
`FonteTransitoria`. A pré-checagem (`fetchVocabularyData`) passa pelo mesmo caminho. A pausa
entre requisições distintas não muda.

**D3. Limite e espera configuráveis, com teto no contrato.**
`[termos] novas_tentativas`: inteiro de 0 a 2 (0 desliga); o teto de 2 é o que o AGENTS.md §9
autoriza. `[termos] espera_nova_tentativa`: segundos, finito e positivo. Antes da k-ésima nova
tentativa, espera `espera × 2^(k−1) × (1 + 0,5 × u)`, com `u` uniforme em [0, 1): com 5 s,
5–7,5 s e 10–15 s. A variação evita repetir em cadência fixa.

**D4. Cliente injetado sem nova tentativa.**
Como a pausa (D3 da change da pausa), as novas tentativas e a espera valem só no caminho
real; o autoteste prova a regra construindo a `Rede` com os valores e o `sleep` substituído.

**D5. Rastro na saída e na mensagem.**
Cada nova tentativa é avisada na saída (instrumento, tarefa, causa, espera). Esgotadas, a
mensagem da `FonteTransitoria` diz quantas novas tentativas foram feitas, e chega assim ao
manifesto da consulta manual.

## Risks / Trade-offs

- No pior caso, um termo faz 3 requisições em vez de 1 por chamada; com o teto de 2 e espera
  de 5 s em diante, a taxa fica abaixo da de uma execução com pausa de 1 s.
- Um bloqueio que se manifeste como reset TCP seria repetido duas vezes antes de parar. O teto
  baixo e a espera crescente limitam o efeito; persistindo o reset, o comando para como hoje.
