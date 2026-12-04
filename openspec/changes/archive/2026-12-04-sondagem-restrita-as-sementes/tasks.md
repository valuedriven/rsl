# Tasks

## 1. Grupo das sementes e composição

- [x] 1.1 Extrair a montagem do grupo de DOIs para uma função compartilhada no módulo de procedimentos (modelo + sementes → texto, incluídas, sem DOI) e fazer `monta_niveis` usá-la; verificar com `projeto autoteste`, casos da anatomia da perda inalterados.
- [x] 1.2 Aceitar `sementes = true` na leitura da fonte e na gramática (campo opcional em `[[sondagens.consultas]]`), com as recusas de forma do requisito "Forma da consulta com sementes reprova" e a exclusividade revista de `texto`/`expressao`; verificar em `documentos gramatica` e por caso de autoteste para cada recusa.
- [x] 1.3 Compor a consulta em `Composicao`: grupo unido por `AND` depois das transformações e antes dos filtros; controle só com as sementes e os filtros; recusas de base sem `[composicao] doi` e de grupo vazio; teto conferido no texto resolvido; origem com as sementes incluídas e as sem DOI. Verificar com `busca sondar` numa cópia com uma consulta de cada forma.

## 2. Autoteste e documentação

- [x] 2.1 Casos de autoteste do requisito "Autoteste prova a restrição às sementes", cada um provado com a composição ou a recusa desligada; `projeto autoteste` sem falha.
- [x] 2.2 Skill `sondar-base`: uma frase, na seção do desenho, sobre o controle só com as sementes e o par por forma ao medir recall de uma transformação; `documentos conferir` sem reprovação.
- [x] 2.3 Conferências transversais: `documentos conferir`, `dados conferir` e `busca gerar` em ensaio nas quatro bases sem diferença nova além da gramática.

## 3. Cobertura lexical (renomeação da aderência)

- [x] 3.1 Grupo `aderencia` dividido em `cobertura ensaiar`, `recuperacao medir` e `recuperacao diagnosticar` no parser; módulo `busca/aderencia.py` → `busca/recuperacao.py` e funções `avalia_aderencia`/`aderencia` com o novo nome; nomes antigos em `autoteste/nomes_antigos.py`, com a recusa desligada fazendo o caso falhar.
- [x] 3.2 Indicador `aderencia` → `recuperacao_sementes` em `busca/indicadores.py`, `avaliacao/` e no relatório; textos impressos ("ADERÊNCIA", "aderência") → recuperação das sementes.
- [x] 3.3 Parâmetro `limiar_aderencia` → `limiar_recuperacao_sementes` em `gramatica.py`, `leitura.py`, `config.py`, `config.toml` e na tabela e regra de ajuste de `docs/protocolo_busca.md`; autoteste com a chave antiga reprovando.
- [x] 3.4 Fontes de texto: `buscas/*/estrategia.toml`, `docs/procedimentos.md`, `docs/avaliacao.toml`, `docs/glossario.toml` (chaves e comandos marcados "passa a"), `docs/plano.md`, `README.md`, `AGENTS.md` e as skills que citam a aderência (`avaliar-busca`, `definir-conjunto-semente`, `adaptar-base`, `estabelecer-controle-terminologico`, `controlar-duplicatas` e demais); regenerar `buscas/*/procedimento.md` por `busca gerar`. `data/historico.md` e as changes arquivadas não mudam.
- [x] 3.5 Varredura final: nenhuma ocorrência de "aderência"/`aderencia` fora de `data/historico.md`, das changes arquivadas, dos nomes retirados das recusas e dos títulos de cenário mantidos (ver design).

## 4. Dry run e composição da sonda

- [x] 4.1 `cobertura ensaiar`: marca "cobertura lexical (dry run)" em toda linha da medida e na ajuda, com a remissão à recuperação das sementes (`recuperacao medir`) como a que se compara ao limiar.
- [x] 4.2 Composição da sonda (EB5) lida do protocolo e relatada ao lado da executada, só pelo título e pelos três campos, com a lista das sementes que só a sonda alcança e as facetas da executada sem termo nelas.
- [x] 4.3 Autoteste: composição da sonda com a sonda desligada fazendo o caso falhar; marca "dry run" ausente fazendo o caso falhar.
- [x] 4.4 `projeto autoteste`, `documentos conferir`, `dados conferir` sem reprovação nova; `cobertura ensaiar` e `busca indicadores` rodados no projeto.

## Workflow follow-up

- Acrescentar ao roteiro da WoS e da Scopus a sondagem de sementes por distância (controle só com as sementes; EB4 nas distâncias 5, 3 e 1 com `sementes = true`), por pedido do pesquisador, depois do apply.
- [x] Verificação (2026-12-04): remover o requisito obsoleto do intervalo de Wilson e trocar a citação de `--aderencia` por `recuperacao medir` na spec delta de `derivacao-das-expressoes`.
- Arquivar a change depois da verificação.
