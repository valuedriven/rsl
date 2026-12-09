# Tarefas

## 1. Regra

- [ ] 1.1 Predicado único do termo só com sugestões (consultado, termos localizados diferentes
      de `["sem sugestões"]`, recomendação vazia) em `termos/decisao.py`; `sem_aceite` deixa de
      contá-lo, e com isso a validação completa e os aceites a dar da listagem; `adota` segue
      exigindo `aceite_ReT = true`, sem aceite derivado
- [ ] 1.2 `coerencia.relatos_classificacao`: termo só com sugestões em "Termo livre" ou em
      "Termos sinônimos ou relacionados" não é relatado, com aceite true, false ou ausente

## 2. Autoteste e conferência

- [ ] 2.1 Casos: sugestão recusada não relatada nem adotada; sugestão sem aceite não deixa a
      validação incompleta nem entra nos aceites a dar; termo com recomendação sem aceite
      continua relatado e pendente; cada caso falhando com o predicado desligado
- [ ] 2.2 `termos validar` sem `--gravar` sobre o projeto: o relato de `contexto educacional`
      (FCT4 pt) some; `documentos validar` e o autoteste sem falha nova
- [ ] 2.3 Skill `estabelecer-controle-terminologico`: o aceite de termo só com sugestões é
      opcional (`true` adota a sugestão; `false` ou ausente mantêm o termo)
