# Proposta

## Why

O `termos buscar --gravar` é interrompido repetidamente por `ConnectionResetError(104)` nas
consultas ao TemaTres da UNESCO (`vocabularyserver.com`, atrás do Cloudflare). A mesma URL,
repetida depois pelo navegador, pelo `curl` e pelo cliente Python do projeto, responde 200 com
JSON válido: o reset é transitório, de rede, e não bloqueio. Como o cliente para no primeiro
erro, cada reset exige reexecutar o comando à mão, e a consulta dos termos pendentes não avança.

O pesquisador decidiu, em 2026-12-08, emendar o AGENTS.md §9 com uma exceção estreita: nova
tentativa automática só para erro de rede transitório, em número limitado e com espera
crescente; bloqueio, limite, erro do servidor e captcha continuam parando na hora.

## What Changes

- Novas chaves `[termos] novas_tentativas` (inteiro de 0 a 2; `2` no projeto) e
  `[termos] espera_nova_tentativa` (segundos, número finito positivo; `5.0` no projeto).
- O cliente HTTP classifica como **transitório** só o erro de rede de conexão interrompida
  ou de tempo esgotado: conexão reiniciada ou abortada pelo par, encerramento sem resposta,
  leitura incompleta, EOF inesperado do TLS e tempo esgotado. Esses sobem como
  `FonteTransitoria`, subclasse de `FonteExterna`.
- A rede do TemaTres (`Rede`) repete a mesma requisição, no mesmo endereço, só diante de
  `FonteTransitoria`, até `novas_tentativas` vezes, esperando `espera × 2^(k−1)` acrescida de
  até 50 % de variação aleatória antes da k-ésima nova tentativa, e avisa cada uma na saída.
  Esgotadas, a falha sobe como hoje, com a mensagem acrescida do número de novas tentativas.
- Continuam interrompendo sem nova tentativa: DNS, conexão recusada, certificado, HTTP 403,
  429, 5xx e qualquer outro diferente de 200, captcha e corpo fora do formato.
- Cliente injetado (autoteste) continua sem nova tentativa e sem espera, salvo nos casos que
  provam a regra.
- AGENTS.md §9, `README.md` (termos de uso das fontes), `config.toml`, `configuracao mostrar`
  e a skill `estabelecer-controle-terminologico` passam a descrever a exceção.
- Fora de escopo: conexão persistente (keep-alive), nova tentativa nos clientes de metadados
  (OpenAlex, Crossref) e do Zotero, outra rota ou outro endereço, e nova tentativa em 5xx.

## Capabilities

### Modified Capabilities

- `validacao-terminologica`: falha de fonte externa interrompe sem nova tentativa, salvo erro
  de rede transitório, que tem novas tentativas limitadas e configuráveis.

## Impact

`AGENTS.md`, `README.md`, `config.toml`, `src/rsl/erros.py`, `src/rsl/config.py`,
`src/rsl/relatorio.py`, `src/rsl/termos/http.py`, `src/rsl/termos/consulta.py`,
`src/rsl/termos/validacao.py`, `src/rsl/autoteste/configuracao.py`,
`src/rsl/autoteste/validacao.py`, `openspec/specs/validacao-terminologica/spec.md` e a skill
`estabelecer-controle-terminologico`.
