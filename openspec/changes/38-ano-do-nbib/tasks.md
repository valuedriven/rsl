# Tarefas

## 1. Ano do `.nbib`

- [x] 1.1 Em `src/rsl/adaptadores/leitores.py`, `le_nbib`: o ano é o último `(19|20)\d{2}`
  isolado do `DP`; sem ele, vazio. Pronto: nas exportações de `tmp/execucoes-2026-12-21/`,
  nenhum ano fora de 1900–2099.
- [x] 1.2 Em `src/rsl/autoteste/busca.py`, `leitor_nbib`: casos dos cenários "Ano depois do número
  do artigo" e "Data sem ano", com o controle de que a regra antiga (quatro primeiros dígitos)
  daria 1280. Pronto: `projeto validar --autoteste --grupo busca` aprova.
- [x] 1.3 Rodar o autoteste completo e commitar o bloco.
