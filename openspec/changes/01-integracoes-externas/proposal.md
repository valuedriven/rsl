# Proposta

## Why

O acesso ao Zotero (`zotero.py`, 1404 linhas) junta credenciais, cliente HTTP, coleções,
cópias locais e a sincronização das sementes, e forma ciclos de import com `leitura.py` e
`metadados.py`. O acesso à rede está em três módulos, cada um com seu jeito de ser
substituído, e oito arquivos do autoteste forjam a rede trocando `urlopen`, `HTTPConnection`
ou `Z.cliente` globalmente. A regra de acesso do AGENTS.md §9 fica espalhada.

## What Changes

- Pacote `src/rsl/integracoes/` com um módulo por fonte externa (Zotero, OpenAlex/Crossref,
  TemaTres), o único lugar do código que abre conexão.
- O `Contexto` entrega as integrações; o autoteste entrega a versão em memória, sem
  monkeypatch global de rede.
- A sincronização das sementes e o complemento dos registros ficam como casos de uso, fora da
  integração.
- Conferência do autoteste: módulo fora de `src/rsl/integracoes/` que importe biblioteca de rede
  reprova.

Refatoração sem efeito sobre comportamento: comandos, flags, chaves do `config.toml`,
mensagens e códigos de saída idênticos.

## Fora de escopo

- Mudar chaves do `config.toml` (decidido manter).
- Uniformizar a política de nova tentativa entre as fontes (mudaria comportamento).
- `RAIZ` e utilitários de arquivo (03); adaptador de base (02); domínio (04).
