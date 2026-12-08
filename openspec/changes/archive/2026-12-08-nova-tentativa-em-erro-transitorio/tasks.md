# Tasks

## 1. Contrato e configuração

- [x] 1.1 Emendar o AGENTS.md §9 com a exceção do erro de rede transitório (no máximo duas
  novas tentativas, espera crescente, nunca em bloqueio, limite, 5xx ou captcha).
- [x] 1.2 Acrescentar `[termos] novas_tentativas` e `[termos] espera_nova_tentativa` ao
  `config.toml`, ao esquema e à validação; exibir em `configuracao mostrar`. Verificar: valores
  fora do domínio reprovam com CONFIGURACAO nomeando a chave.

## 2. Cliente

- [x] 2.1 `FonteTransitoria` em `erros.py`; classificação em `http.requisicao`.
- [x] 2.2 Nova tentativa na `Rede`, com espera crescente e aviso; valores da configuração só
  no cliente real.
- [x] 2.3 Autoteste: classificação (reset, timeout, EOF do TLS transitórios; DNS, recusa, 429
  não), reset seguido de sucesso, reset persistente com três requisições e esperas crescentes,
  429 sem nova tentativa, zero desligando, configuração inválida, e prova de que os casos
  reprovam quando a repetição é desligada ou estendida a toda `FonteExterna`.

## 3. Documentação e fecho

- [x] 3.1 `README.md`, docstrings de `http.py`/`consulta.py`/`tematres.py` e a skill
  `estabelecer-controle-terminologico`.
- [x] 3.2 `autoteste executar` e `openspec validate "nova-tentativa-em-erro-transitorio"
  --strict`.

## Resultado da verificação

- `autoteste executar`: 2138 casos executados, todos com o resultado esperado; PARCIAL por 6
  casos não executados (leitura da execução de retorno zero: nenhuma base com execução da
  executada e de expressão derivável), a mesma ausência de dado já registrada antes desta change.
- Prova de reprovação do grupo novo, fora do autoteste: com a repetição estendida a toda
  `FonteExterna`, reprova o caso do 429; com a repetição desligada, reprovam o reset seguido de
  sucesso e o reset persistente.
- `openspec validate "nova-tentativa-em-erro-transitorio" --strict`: mudança válida.
