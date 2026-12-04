# Tasks

## 1. Grupo das sementes e composição

- [x] 1.1 Extrair a montagem do grupo de DOIs para uma função compartilhada no módulo de procedimentos (modelo + sementes → texto, incluídas, sem DOI) e fazer `monta_niveis` usá-la; verificar com `projeto autoteste`, casos da anatomia da perda inalterados.
- [x] 1.2 Aceitar `sementes = true` na leitura da fonte e na gramática (campo opcional em `[[sondagens.consultas]]`), com as recusas de forma do requisito "Forma da consulta com sementes reprova" e a exclusividade revista de `texto`/`expressao`; verificar em `documentos gramatica` e por caso de autoteste para cada recusa.
- [x] 1.3 Compor a consulta em `Composicao`: grupo unido por `AND` depois das transformações e antes dos filtros; controle só com as sementes e os filtros; recusas de base sem `[composicao] doi` e de grupo vazio; teto conferido no texto resolvido; origem com as sementes incluídas e as sem DOI. Verificar com `busca sondar` numa cópia com uma consulta de cada forma.

## 2. Autoteste e documentação

- [x] 2.1 Casos de autoteste do requisito "Autoteste prova a restrição às sementes", cada um provado com a composição ou a recusa desligada; `projeto autoteste` sem falha.
- [x] 2.2 Skill `sondar-base`: uma frase, na seção do desenho, sobre o controle só com as sementes e o par por forma ao medir recall de uma transformação; `documentos conferir` sem reprovação.
- [x] 2.3 Conferências transversais: `documentos conferir`, `dados conferir` e `busca gerar` em ensaio nas quatro bases sem diferença nova além da gramática.

## Workflow follow-up

- Acrescentar ao roteiro da WoS e da Scopus a sondagem de sementes por distância (controle só com as sementes; EB4 nas distâncias 5, 3 e 1 com `sementes = true`), por pedido do pesquisador, depois do apply.
- Arquivar a change depois da verificação.
