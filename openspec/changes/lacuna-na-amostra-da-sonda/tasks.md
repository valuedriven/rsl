## 1. Arquivo da amostra

- [ ] 1.1 Acrescentar a tabela `facetas` aos campos do pesquisador da amostra: leitura com chaves validadas contra as facetas do protocolo e valores booleanos, arquivo sem a tabela lido como não classificado, gravação como tabela inline (`facetas = {}` na entrada nova), cabeçalho do arquivo dizendo o que editar; ordem `chave`, `elegivel`, `facetas`, `nota`.
- [ ] 1.2 Preservar `facetas` na regravação, em `[[fora_da_amostra]]` e no relato das chaves que saíram da perda; contar como classificada a entrada com qualquer campo do pesquisador preenchido.
- [ ] 1.3 Na leitura comum à conferência, à simulação e aos indicadores, recusar com DADOS `elegivel = "sim"` cujas facetas `true`, com todas as facetas classificadas, não satisfazem a composição da executada, reutilizando a avaliação de composição existente.

## 2. Lacuna e perfil

- [ ] 2.1 `conferencia sensibilidade`: lacuna (âncoras `true`, não âncoras `false`) com numerador e denominador, contagem de `true` por faceta e entradas por classificar, sem leitura de regra.
- [ ] 2.2 Relatório de indicadores: indicador da lacuna por base, com estados `medido`, `parcial`, `defasado` e `não medido`, contagem por faceta, declaração de alcance e sem limiar; incluído na lista de indicadores e na saída `--json`.
- [ ] 2.3 Skill `avaliar-busca`: uma frase sobre a classificação por faceta da amostra e o indicador descritivo.

## 3. Prova

- [ ] 3.1 Casos de autoteste do requisito "Autoteste prova a classificação por faceta" e do indicador, cada um demonstrado com o comportamento desligado; `projeto autoteste` sem falha.
- [ ] 3.2 Rodar `conferencia sensibilidade wos` e `scopus` numa cópia e conferir que os arquivos atuais ganham `facetas = {}` sem perder `elegivel` nem `nota`; `documentos conferir`, `dados conferir` e `catalogo gerar` sem reprovação nova.
