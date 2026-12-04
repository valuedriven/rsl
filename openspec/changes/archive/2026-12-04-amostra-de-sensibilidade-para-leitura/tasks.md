# Tasks

## 1. Forma do arquivo

- [x] 1.1 Gravação: ordem `doi`, `titulo`, `ano`, `palavras_chave`, `resumo`, `facetas`, `nota`, `elegivel`; sem `chave`; `resumo` só nas entradas sem `elegivel` e nunca em `[[fora_da_amostra]]`; cabeçalho do arquivo com as instruções novas (apagar `resumo` ao anotar `elegivel`; `doi`/`titulo` não se editam).
- [x] 1.2 Leitura: chave calculada por `chave_dedup` sobre `doi`/`titulo`; campo `chave` presente sai com DADOS; `VALORES_ELEGIVEL` = vazio, `yes`, `no`, e `elegivel_de` passa a usar `yes`; entrada classificada com `resumo` sai com DADOS, nomeando arquivo e chaves.
- [x] 1.3 Preservação na regravação pela chave calculada, com os casos atuais de autoteste (regeneração byte a byte, fora da perda, fora da amostra, volta à amostra) passando.

## 2. Versionamento

- [x] 2.1 `dados conferir --indice`: lê no índice do git cada arquivo de `[analise] sensibilidade` e sai REPROVADO com `resumo`, nomeando arquivo e chaves; arquivo fora do índice não é lido.
- [x] 2.2 `.githooks/pre-commit` executando a conferência; instrução de ativação (`git config core.hooksPath .githooks`) e o limite (`--no-verify`) no `README.md`.

## 3. Autoteste

- [x] 3.1 Casos do requisito "Autoteste prova a remoção do resumo", cada um falhando com a recusa ou a remoção desligada; casos de `yes`/`no`, de `sim` recusado, de `chave` recusada e de entrada sem DOI.
- [x] 3.2 `projeto autoteste` sem falha.

## 4. Migração e documentação

- [x] 4.1 Script de migração único (fora de `src/`), aplicado aos quatro arquivos de `analise/`: chave calculada igual à antiga em toda entrada, `sim`→`yes`, `não`→`no`, ordem nova, `palavras_chave` e `resumo` do cache nas entradas sem `elegivel`; contagem de entradas e de cada valor de `elegivel` igual antes e depois.
- [x] 4.2 Skill `avaliar-busca`, `docs/procedimentos.md` e `docs/glossario.toml`: valores `yes`/`no`, apagar o resumo ao classificar, versionamento só sem resumo.
- [x] 4.3 `documentos conferir`, `dados conferir`, `busca indicadores` e `conferencia sensibilidade` (bases não defasadas) sem reprovação nova.
