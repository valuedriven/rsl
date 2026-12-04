# Tasks

## 1. Critério compartilhado

- [x] 1.1 `busca/indicadores.py`: `defasagens(b, consultas)` com os textos vigentes de todas as consultas da expressão (partição) e os motivos "sem texto registrado", "texto diferente do vigente" e "texto vigente indeterminável"; `defasadas` deriva dela, com a mesma assinatura, sem o motivo indeterminável. Verificação: casos existentes de `defasado` no autoteste dos indicadores e da avaliação seguem passando.
- [x] 1.2 `busca/registro.py`: `exige_vigentes(b, sigla, expressoes, validas)` levanta `Reprovado` com uma linha por execução defasada (base, expressão, execução, identificador, motivo) e a ação de reexecutar e importar. Verificação: coberta pelos casos do grupo 3.

## 2. Guarda nas conferências

- [x] 2.1 `conferencia sensibilidade`: guarda por base antes de ler a classificação anterior e de gravar; base recusada é relatada e pulada; código final por `mais_grave`. Verificação: `conferencia sensibilidade` no projeto sai REPROVADO nomeando WoS e Scopus, e `git diff analise/` não muda.
- [x] 2.2 `conferencia fidelidade`: guarda em `fidelidade()` antes de `mede_divergencia`, sobre a executada e, sem ARQUIVO, a expressão de conferência; `mede_divergencia` inalterada. Verificação: `conferencia fidelidade wos EB2` no projeto sai REPROVADO sem gravar `tmp/fidelidade_wos_eb2.csv` novo.
- [x] 2.3 `conferencia simular`: guarda no início de `analisa`, antes de `le_amostra`. Verificação: `conferencia simular scopus` no projeto sai REPROVADO pela defasagem.

## 3. Prova

- [x] 3.1 Autoteste da sensibilidade: texto diferente do vigente na EB4 e na EB5, só na EB5, sem texto, vigente; recusa sem gravar (arquivo de sensibilidade inalterado byte a byte); várias bases com uma defasada. Cada caso demonstrado com a guarda desligada (o caso passa a falhar).
- [x] 3.2 Autoteste da fidelidade: executada defasada, execução direta defasada, ARQUIVO com executada vigente e com executada defasada; demonstrado com a guarda desligada.
- [x] 3.3 Autoteste da simulação: execução defasada recusa antes da amostra e sem gravar candidatos; demonstrado com a guarda desligada.
- [x] 3.4 Autoteste dos indicadores: expressão particionada com execução fora das consultas vigentes sai `defasado`; partição vigente não; demonstrado com o tratamento da partição desligado.
- [ ] 3.5 Casos sintéticos existentes da sensibilidade, da fidelidade e da simulação ajustados para registrar o texto vigente, sem afrouxar asserção. `projeto autoteste` sem falha.

## 4. Documentação e conferências transversais

- [x] 4.1 Skill `avaliar-busca`: uma frase dizendo que as três conferências recusam execução defasada e que a correção é reexecutar e importar. Verificação: `catalogo gerar` sem reprovação.
- [x] 4.2 `documentos conferir`, `dados conferir` e `openspec validate conferencias-recusam-execucao-defasada --strict` sem reprovação nova.
