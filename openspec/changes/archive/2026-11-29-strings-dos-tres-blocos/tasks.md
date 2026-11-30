# Tasks

## 1. Código e prova da STR visual

- [x] 1.1 Ajustar o autoteste para esperar os três blocos e confirmar que ele falha com o código atual; verificar com `python3 -m rsl projeto autoteste` que o caso de sinônimo na STR reprova antes da mudança.
- [x] 1.2 Trocar `LINHAS_STR` por `LINHAS_CT` em `src/rsl/gramatica.py`, ajustar a ordem e as mensagens em `src/rsl/geracao.py` e remover o caso de sinônimos de `fora_da_str`; verificar com `python3 -m rsl strings gerar` que o protocolo corrente não tem diferença e o comando sai OK.
- [x] 1.3 Ajustar `src/rsl/coerencia.py` para nomear as linhas que compõem a STR e conferir o termo de sinônimos como termo esperado; verificar com `python3 -m rsl documentos conferir` que a conferência passa no protocolo corrente.
- [x] 1.4 Rodar `python3 -m rsl projeto autoteste` e confirmar que os casos de sinônimo na STR e de sinônimo ausente passam, e que o caso antigo de exclusão não existe mais.

## 2. Skills e documentos

- [x] 2.1 Atualizar `destacar-termos-da-questao` para dizer que os três blocos são vocabulário de busca e que a STR é visual; verificar com `grep` que não resta a frase “e só por elas”.
- [x] 2.2 Atualizar `gerar-strings-de-busca` e `gerar-procedimento-de-busca` para retirar “termo livre e descritores” e explicar que a linha de sinônimos entra; verificar com `grep` que as duas skills citam as três linhas.
- [x] 2.3 Atualizar `README.md` e `docs/procedimentos.md` para remeter à regra de `geracao-das-strings` sem enumerar duas linhas; verificar com `grep` que não há “Termo livre e Descritores” na precedência.

## 3. Integração

- [x] 3.1 Rodar a sequência `python3 -m rsl strings gerar`, `python3 -m rsl documentos conferir` e `python3 -m rsl projeto autoteste` e confirmar que os três terminam em OK.
- [x] 3.2 Conferir que a delta de `protocolo-busca-cinco-colunas` não fixa duas linhas e que `openspec validate protocolo-busca-cinco-colunas` continua válido.
