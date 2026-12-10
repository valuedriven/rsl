## 1. Preparação

- [x] 1.1 Branch `01-integracoes-externas` e worktree `../rsl-integracoes`, a partir do `main`
      (`OPENCODE.md`, "Git das changes"); `autoteste executar` aprovado como linha de base e
      saídas de referência de `documentos validar`, `dados validar` e `projeto mostrar --copia`
      guardadas em `tmp/`

## 2. Integração do Zotero

- [ ] 2.1 `src/rsl/integracoes/zotero/` com cliente, biblioteca, item e cópia (decisão 2);
      `marcador.py` absorvido; importadores atualizados sem reexportação; ciclo
      `leitura`/`metadados` → `zotero` desfeito
- [ ] 2.2 Casos de uso de complemento e sincronização das sementes em
      `src/rsl/sincronizacao_sementes.py`, com `cmd_sincronizar`; `__main__` apontando para ele
- [ ] 2.3 Autoteste aprovado

## 3. Metadados e TemaTres

- [ ] 3.1 `src/rsl/integracoes/metadados.py` com consulta, leitura das respostas e cache; a parte
      sobre sementes no caso de uso
- [ ] 3.2 `src/rsl/integracoes/tematres.py` com `termos/http.py`, `termos/tematres.py` e a `Rede`;
      política de nova tentativa inalterada
- [ ] 3.3 Autoteste aprovado

## 4. Seam no Contexto

- [ ] 4.1 `Contexto.integracoes` construído da configuração; `abrir`, `cliente_` e `chamar`
      retirados das assinaturas fora de `src/rsl/integracoes/`
- [ ] 4.2 `src/rsl/integracoes/memoria.py` a partir dos servidores falsos; `Contexto` do autoteste
      com o adapter em memória por padrão
- [ ] 4.3 Autoteste aprovado

## 5. Autoteste sem monkeypatch de rede

- [ ] 5.1 `avaliacao`, `indicadores`, `busca`, `zotero`, `sincronizacao`, `validacao`, `versao`
      e `geracao` do autoteste usando o adapter em memória; retiradas as trocas de `urlopen`,
      `HTTPConnection` e `Z.cliente`
- [ ] 5.2 Conferência: import de biblioteca de rede fora de `src/rsl/integracoes/` reprova,
      demonstrada com módulo sintético que a faz reprovar
- [ ] 5.3 Autoteste aprovado

## 6. Encerramento

- [ ] 6.1 Saídas de referência da 1.1 idênticas; `documentos validar` e `dados validar`
      aprovados
- [ ] 6.2 Ensaio do pesquisador com o Zotero aberto: `indicadores gerar --copia` e `sementes
      sincronizar` sem `--gravar` com o mesmo resultado de antes (consulta a fonte externa: passo
      dele)
