# Proposta

## Why

O guia passou a usar rótulos no plural com itens aninhados e a citar comandos sem o prefixo
`python3 -m rsl`. O leitor do catálogo recusa essa forma: `catalogo gerar` e `autoteste
executar` param com DADOS.

## What Changes

- Rótulos aceitos: `Fonte`, `Fontes`, `Script`, `Scripts`, `Skill`, `Skills`, `Apoio` e
  `Ordem`. **BREAKING**: saem `Skill principal` e `Script principal`.
- Sob um rótulo, cada linha aninhada (`    - item`) é um item. Linha sem rótulo no nível do
  subitem é subpasso: aparece no catálogo e cobre o passo. Indentação de 3 espaços é erro.
- Em script, cada item ocupa uma linha, e o primeiro trecho em crase é o comando citado, com
  ou sem o prefixo `python3 -m rsl`.
- **BREAKING**: saem os papéis das skills (principal, subordinada, transversal) e as âncoras de
  skill e de comando. Ficam a skill órfã e o comando sem citação nem tabela de transversais.

Fora de escopo: contagem de passos, marcadores do bloco gerado e conteúdo
dos passos.

## Capabilities

### New Capabilities

(nenhuma)

### Modified Capabilities

- `catalogo-de-apoio`: forma dos subitens, subpasso na cobertura, citação de comando, retirada
  de papéis e âncoras.
- `gramatica-do-protocolo`: rótulos exibidos no grupo do guia.

## Impact

`src/rsl/catalogo.py`, `src/rsl/gramatica.py`, `src/rsl/autoteste/catalogo.py`,
`docs/procedimentos.md` (rótulos, seção "Papel das skills", bloco gerado).
