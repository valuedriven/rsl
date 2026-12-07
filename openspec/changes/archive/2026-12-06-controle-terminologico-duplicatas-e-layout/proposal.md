# Proposal

## Why

O registro da validação terminológica usa nomes que não distinguem o termo informado do localizado e do recomendado, e o `termos validar` não resolve duplicatas nem inclui versões nas outras línguas. Isso deixa trabalho manual repetido e permite que o quadro permaneça com o mesmo termo em colunas ou linhas distintas.

## What Changes

- Renomear o layout do registro: `termo` → `termo_informado`, `termos_recomendados` → `termos_localizados`; acrescentar `termo_recomendado`; trocar `parecer_ReT` por `aceite_ReT` booleano. **BREAKING** para o formato do arquivo, com migração no próximo `--gravar`.
- Calcular `termo_recomendado` como o mais próximo do termo informado, restrito ao grupo da recomendação quando houver; sem sugestões, o próprio termo informado; e adotá-lo com o aceite, haja ou não recomendação.
- Fazer `termos validar` consultar os instrumentos sempre que houver célula pendente de idioma e, com `--gravar`, incluir o candidato, remover duplicatas, adotar, substituir/mover e regenerar as STRs.
- Remover duplicatas por precedência `Descritores > Relacionados > Livre`, com o nativo antes dos demais; elas continuam reprovando a etapa 1 e são removidas pelo `--gravar`.
- Compartilhar as regras de duplicata com `documentos validar`.

## Capabilities

### Modified Capabilities

- `validacao-terminologica`: layout do registro, cálculo de `termo_recomendado`, adoção, duplicatas e sugestão de versões no `validar`.

## Impact

`src/rsl/termos/` (registro, validação, quadro, consulta, decisão), `src/rsl/coerencia.py`, autoteste, `data/validacao_terminologica.toml`, README e skill.

Fora de escopo: retirar `termos sugerir`, mudar a consulta principal de `termos buscar`, a geração das STRs e a estrutura do protocolo.
