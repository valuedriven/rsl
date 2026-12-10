# Proposta

## Why

O acesso ao Zotero (`zotero.py`) junta credenciais, cliente HTTP, coleções, cópia local,
restauração e a sincronização das sementes, e forma ciclos de import com `leitura.py` e
`metadados.py`. Os testes forjam a rede trocando `urlopen` global em quatro arquivos do
autoteste. A regra de acesso do AGENTS.md §9 fica espalhada.

## What Changes

- `src/integracoes/`: um módulo por fonte externa (Zotero, OpenAlex/Crossref, TemaTres), cada
  um com interface pequena e dois adapters: HTTP e em memória.
- O `Contexto` entrega as integrações; nenhum outro módulo abre conexão.
- A sincronização das sementes sai do módulo do Zotero e vira caso de uso; a cópia local e o
  marcador passam para a integração do Zotero.
- O autoteste usa o adapter em memória, sem monkeypatch global de rede.

## Decisão pendente do pesquisador

Mover `[zotero]`, `[metadados]` e a pausa/novas tentativas de `[termos]` para
`[integracoes.*]` do `config.toml` (muda a configuração: exige delta de spec) ou manter as
chaves. Em nenhum caso os ids vão para `instrumentos_ferramentas.toml`.

## Fora de escopo

- Comportamento das leituras e gravações no Zotero, inclusive `--force` e `--copia`.
- Change `copia-das-sementes-opcional`: ordem relativa a decidir.
- Adaptador de base (02) e domínio (04).
