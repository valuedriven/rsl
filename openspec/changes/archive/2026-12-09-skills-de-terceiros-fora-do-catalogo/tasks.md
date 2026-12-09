## 1. Leitura das skills de terceiros

- [x] 1.1 Em `catalogo.carrega`, ler `skills-lock.json` da raiz (ausente → conjunto vazio; ilegível → `DadosInvalidos` com o nome do arquivo) e separar as pastas com entrada nele em `Entradas.terceiros`, fora de `Entradas.skills`
- [x] 1.2 Acrescentar a regra `skill_terceiros` a `REGRAS`: passo que cita skill de `terceiros` reprova, nomeando a skill como de terceiros e o passo (sem acusar também `skill_existe`)

## 2. Autoteste

- [x] 2.1 Caso que injeta citação de skill de terceiros: reprova ligada, falha desligada
- [x] 2.2 Caso de skill de terceiros não citada: aprova, e a skill não aparece no índice por skill nem no `--json`
- [x] 2.3 Caso sem `skills-lock.json`: skill não citada continua órfã
- [x] 2.4 Caso de lock ilegível: `DadosInvalidos`, nomeando o arquivo

## 3. Conferência

- [x] 3.1 `autoteste executar` sem falha (as 13 falhas do grupo `catalogo` desaparecem)
- [x] 3.2 `catalogo gerar` no projeto real aprova sem relatar as quatro skills; bloco gravado sem mudança
