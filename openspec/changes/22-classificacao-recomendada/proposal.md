# Proposta

## Por quê

Hoje, quando a consulta não recomenda nada, o campo da recomendação simplesmente não aparece
na tabela do termo. Isso não se distingue de uma falha de gravação. Foi o que aconteceu com
`educacional` (FCT2), que só tinha sugestões por prefixo. Decisões do pesquisador em
2026-12-13: o campo se grava sempre e passa a se chamar `classificacao_recomendada`.

## O que muda

- **BREAKING**: o campo da recomendação no arquivo de termos passa a se chamar
  `classificacao_recomendada`. O nome antigo sai do esquema e reprova na leitura.
- O domínio ganha dois valores, `sugestão` e `sem sugestões`, que se somam a `descritor` e
  `sinônimo`. No termo consultado, o campo sempre se grava.
- `sugestão` e `sem sugestões` não impõem linha. A similaridade continua sem recomendar
  linha, e a linha esperada não muda.
- Um valor incoerente com `termos_localizados` reprova na leitura. Quando o campo falta num
  termo consultado, ele é derivado na leitura e gravado pelo `--gravar`.

## Fora de escopo

- As regras da linha esperada, a validação completa e o aceite.
- Uma nova consulta aos tesauros: a migração não faz requisição.
- O campo `termo_recomendado`.

## Capacidades

### Novas capacidades

Nenhuma.

### Capacidades modificadas

- `validacao-terminologica`: nome, domínio e gravação do campo, e os requisitos que citam o
  campo.
- `gestao-dos-termos`: os campos do arquivo de termos.

## Impacto

- Código: `src/rsl/dominio/termos.py`, `src/rsl/termos/` (registro, consulta, decisao,
  validacao, consistencia, manifesto) e o autoteste.
- Documentação: o README, as skills `estabelecer-controle-terminologico` e
  `destacar-termos-da-questao` e o cabeçalho do arquivo de termos.
- Dados: `docs/protocolo/termos.toml`. A chave se renomeia por substituição de texto. Os
  valores que faltam são preenchidos por `termos validar --gravar`, que é passo do
  pesquisador.
