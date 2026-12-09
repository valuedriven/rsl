# Proposal

## Why

A cópia das sementes (`[temporarios] zotero`) é a única dependência dura do `tmp/`: sem ela,
quase todo subcomando sai com DADOS, mesmo com o Zotero disponível. As cópias das execuções já
são obtidas sob demanda.

## What Changes

- **BREAKING** A cópia das sementes vira cache opcional: ausente, o subcomando a obtém do
  Zotero pela via de `[zotero] acesso`, grava-a e segue, em vez de sair com DADOS.
- **BREAKING** Sem cópia e sem Zotero, sai FONTE_EXTERNA, nomeando a via e a coleção.
- A cópia existente mantém a regra: a análise confere e baixa só o que mudou; `projeto
  mostrar`/`avaliar` não a conferem e a obtêm só quando falta.
- `sementes sincronizar --gravar` continua a atualização explícita; apagar o `tmp/` só reobtém
  a cópia. Protocolo, critérios e registros seguem lidos das fontes versionadas.

## Capabilities

### Modified Capabilities

- `metadados-das-sementes`: cópia obtida sob demanda, não exigida.
- `acesso-ao-zotero`: leitura da coleção pela via configurada quando falta a cópia.

## Fora de escopo

- O cache das execuções e as changes ativas de TOML e caminho literal; migração de dados.

## Impact

- `Contexto.zotero`, `busca/copias.py`, `zotero.py` e autoteste.
