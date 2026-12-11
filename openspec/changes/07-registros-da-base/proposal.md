# Proposta

## Why

Os registros da pasta de cada base (`execucoes.toml` e os resultados do `sondagens.toml`)
não têm dono. Leitura, vocabulário, regra da execução vazia, caminho do cache e conferência
estão espalhados por sete módulos. Por isso a mesma regra existe em mais de uma cópia, e o
autoteste monta o registro em disco para testar regras.

## What Changes

- Cada registro da pasta da base passa a ter um dono, que o lê, grava e confere, e define o
  vocabulário e os predicados dele (estado, status, execução vazia, versão ativa, caminho do
  cache).
- A leitura passa pelo `Contexto`, de modo que a cópia em memória da pasta da base também
  cobre os registros.
- As conferências que a 06 reparte para a conferência das buscas passam a ser chamadas no
  dono do registro.
- O código sem chamador é retirado.

Refatoração sem efeito sobre comportamento.

## Fora de escopo

- Mudar campo, regra, mensagem ou código de saída de qualquer conferência.
- Mudar comando ou opção (06), inclusive a base de resolução do `--lote` (pendência da 06).
- Esquema declarativo do registro.
- Regras dos termos (08) e a forma do domínio do protocolo.

## Impact

Depois da 06 arquivada. `busca/*`, `dados`, `sondagens`, `avaliacao/estado`,
`avaliacao/registro`, `auditoria_corpus`, `contexto` e o autoteste das buscas.
