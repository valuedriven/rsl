# Tarefas

## 1. Achado tipado e orientação

- [x] 1.1 Dar `tipo` aos relatos e problemas de `documentos validar`, sem mudar o texto
      atual; criar a tabela `tipo → orientação` e imprimir a orientação ao fim de cada bloco,
      uma vez por tipo, sem afetar o código de saída
- [x] 1.2 Autoteste: todo tipo com ação tem orientação; um tipo novo sem entrada faz o
      autoteste falhar; um bloco só de medida não traz orientação

## 2. Classificação

- [x] 2.1 Em `relatos_classificacao`, não relatar o termo com `aceite_ReT = true` e sem
      recomendação
- [x] 2.2 `termos validar`: seção de relato da classificação depois dos blocos, pela mesma
      função, com "— sem ocorrências" quando vazia e a orientação no fim
- [x] 2.3 Autoteste: aceito sem recomendação não aparece; sem aceite aparece; os dois
      comandos relatam o mesmo conjunto

## 3. Documentação e fechamento

- [x] 3.1 Ajustar a ajuda (`-h`) de `termos validar`; skill
      `estabelecer-controle-terminologico`: a seção nova e a orientação
- [x] 3.2 `autoteste executar` completo; `documentos validar` e `termos validar` no projeto
      real, conferindo que os relatos do aceito sem recomendação somem e que os dois comandos
      dizem o mesmo
