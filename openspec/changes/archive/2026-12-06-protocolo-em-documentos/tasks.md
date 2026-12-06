# Tarefas

## 1. Esquema e carga

- [x] 1.1 Em `config.py`: subseção `protocolo: ("busca", "analise")` em `[documentos]`, raiz sem chaves, validação de faltantes e desconhecidas descendo à subseção; `RETIRADAS` com `protocolo` (raiz) e `documentos.protocolo_analise`, mensagens nomeando a chave nova. Verificação: `python3 -m rsl configuracao mostrar` com o `config.toml` antigo sai com código 3 e a mensagem de retirada.
- [x] 1.2 Função que lista as folhas de `[documentos]` a partir do esquema (sem os padrões com marcador); `carrega` e `Configuracao.protocolo()` usam `documentos.protocolo.busca`, com mensagem que nomeia `[documentos.protocolo] busca` e o caminho. Verificação: autoteste de configuração (bloco 3).
- [x] 1.3 `config.toml`: mover as duas chaves para `[documentos.protocolo]` e atualizar os comentários do cabeçalho e de `informacoes_gerais`. Verificação: `python3 -m rsl configuracao mostrar` sai com 0 e exibe `[documentos.protocolo] busca`.

## 2. Consumidores

- [x] 2.1 `contexto.py`, `relatorio.py` (linha do protocolo e lista de documentos), `avaliacao/etapa.py` (rótulo passa a ser a chave `documentos.protocolo.busca`) e `coerencia.problemas_documentos`, que passa a iterar a função de 1.2 menos `busca`. Verificação: `grep -rn 'valor("protocolo")\|protocolo_analise' src` sem resultado fora de `RETIRADAS` e autoteste.

## 3. Autoteste

- [x] 3.1 `autoteste/configuracao.py`: casos das duas chaves retiradas; caso de `busca` ausente na carga (substitui o de "chave `protocolo` apontando arquivo inexistente"); `_documentos_ausentes` itera a função de 1.2 e afirma que cada folha cai em exatamente uma das duas conferências; controle com a conferência desligada continua falhando. Ajustar `autoteste/versao.py:396`, `validacao.py:1126` e o W3 de `avaliacao.py` (folhas aninhadas, `busca` mantida). Verificação: `python3 -m rsl autoteste executar` sai com 0, e cada caso novo falha quando a regra correspondente é desligada.
- [x] 3.2 `autoteste/configuracao.py`: caso do protocolo de busca apontado noutra cópia — o contexto lê o arquivo apontado e `configuracao mostrar` exibe o caminho e a chave `[documentos.protocolo] busca`. Verificação: o caso novo passa e falharia se `Configuracao.protocolo()` deixasse de usar a chave.

## 4. Documentação

- [x] 4.1 `README.md` (linhas da localização dos documentos e da tabela de documentos) e `docs/procedimentos.md` (referência a `protocolo_analise`; o arquivo tem alterações do pesquisador não commitadas — editar sobre a versão corrente). Verificação: `grep -nE '^(protocolo|protocolo_analise)[[:space:]]*=' config.toml` e `grep -rn '\[documentos\] protocolo_analise' README.md docs` sem resultado — o nome do arquivo `docs/protocolo_analise.md` não conta; `python3 -m rsl catalogo gerar` sem divergência.
- [x] 4.2 `.agents/skills/analisar-conteudo-dos-estudos/SKILL.md` (linhas 20–21): `[documentos] protocolo_analise` passa a `[documentos.protocolo] analise`; varrer `.agents/skills/` e `OPENCODE.md` pelos nomes antigos. Verificação: `grep -rn '\[documentos\] protocolo_analise\|documentos\.protocolo_analise' .agents OPENCODE.md` sem resultado.
