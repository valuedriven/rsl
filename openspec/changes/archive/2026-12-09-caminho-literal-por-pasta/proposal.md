# Proposta

## Why

A conferência de caminho literal (`documentos validar`) procura só o caminho resolvido de uma
chave vigente. Passam sem aviso o caminho com marcador (`tmp/perda_<base>.csv`, na skill
`avaliar-busca`) e o caminho de uma pasta que já não existe (`analise/sensibilidade_<base>.toml`,
no glossário).

## What Changes

- A conferência passa a reprovar também o caminho de uma chave com marcador (`<base>`,
  `{base}`, `*`) e o caminho de uma chave de seção retirada, nomeando a chave a citar ou a que
  substituiu a retirada. Caminho sob pasta de seção sem chave configurada não reprova, porque
  não há chave a citar.
- Endereço com esquema e caminho fora das pastas de seção continuam aprovando. Um nome fixo
  dentro da pasta da base (`adaptador.toml`) continua citável sozinho, porque não começa por
  pasta.

## Capabilities

### Modified Capabilities

- `organizacao-por-entidades` (requisito "Caminho escrito só na configuração").

## Fora de escopo

- O protocolo de busca em TOML (change `decomposicao-do-protocolo`) e o registro em TOML
  (change `registro-das-execucoes-em-toml`).
- Mudar quais chaves existem ou onde ficam.
