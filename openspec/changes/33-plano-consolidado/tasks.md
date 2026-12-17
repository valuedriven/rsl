# Tasks

## 1. Ponto único do ensaio e da gravação

- [x] 1.1 Extrair de `src/rsl/protocolo_legivel.py` (`gera`, `_diferenca`, `releitura` e a mensagem do defasado de `problema_do_gerado`) uma função comum de saída gerada — ensaio com diferença, recusa por releitura divergente, gravação atômica por `arquivos.grava` — parametrizada pela chave de saída, pelo montador e pelo comando que atualiza (design, decisão 4). `protocolo_legivel.gera` passa a usá-la, sem mudar mensagem nem código de saída. Pronto quando `--grupo protocolo-legivel` passa sem alteração de caso.
- [x] 1.2 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 2. Plano legível com modelo

- [x] 2.1 `src/rsl/config.py` (`ESQUEMA["gestao"]` e `ESQUEMA["relato"]`) e `config.toml`: `[gestao] modelo_plano = "docs/gestao/modelo_plano.md"` (fonte do pesquisador; marcadores em `projeto mostrar --gramatica`) e `[relato] plano = "docs/relato/plano.md"` (saída de `projeto gerar --plano --gravar`; não se edita). `src/rsl/contexto.py`: textos das fontes de `[gestao.plano]` (por `_config.folhas("gestao.plano")`), do modelo e do gerado, com cópia em memória para o autoteste.
- [x] 2.2 `src/rsl/plano_legivel.py` (novo): `monta(fontes, modelo)` pelo `src/rsl/modelo.py` da change 32, com as seções = chaves de `[gestao.plano]` e a expansão literal do texto do arquivo (design, decisão 2); reprovação com PROTOCOLO_ILEGIVEL nomeando `[gestao] modelo_plano`. `gera` usa a função da 1.1 com `[relato] plano` e `projeto gerar --plano --gravar`; a releitura relê fontes e modelo. `src/rsl/tabela_de_comandos.py`, `Comando("projeto", "gerar", …)`: opção `plano` (atributo), exclusiva com `catalogo`, e o despacho para `plano_legivel.cmd_gerar`.
- [x] 2.3 Remissões (design, decisão 6): mapa `[gestao.plano] <chave>` → primeiro título do arquivo, passado à substituição de `src/rsl/modelo.py`; cenários "Remissão a seção do plano" e "Remissão ao protocolo no plano" em `src/rsl/autoteste/plano_legivel.py`.
- [x] 2.4 `docs/gestao/modelo_plano.md` (novo): os oito marcadores na ordem do esquema, separados por linha em branco (design, decisão 3). `src/rsl/contrato.py`: grupo do modelo do plano, derivado das chaves de `[gestao.plano]`.
- [x] 2.5 `src/rsl/autoteste/plano_legivel.py` (novo) e registro em `src/rsl/autoteste/__init__.py` (`grupos`, chave `plano-legivel`): cenários "Ordem das seções", "Texto fixo do modelo do plano", "Seção do plano sem marcador", "Marcador desconhecido no plano", "Completude do plano desligada", "Plano atualizado", "Seção alterada", "Fonte alterada durante a gravação", "Edição à mão" e "Conferência desligada", em pasta temporária e modelo em memória, nunca nos arquivos do projeto. `src/rsl/autoteste/gramatica.py` (`--grupo gramatica`): "Grupo do modelo do plano". O caso de interface (`--grupo interface`) que confere a tabela de comandos deve aceitar a opção nova sem afrouxar.
- [x] 2.6 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 3. Saída e documentação

- [ ] 3.1 `python3 -m rsl projeto gerar --plano` (ensaio) e, conferida a diferença, `--gravar`, que grava `docs/relato/plano.md` (arquivo do projeto, sem consulta externa).
- [ ] 3.2 `guia/conferencias_transversais.md`: linha de `projeto gerar --plano`, "após alterar um arquivo de `[gestao.plano]` ou o modelo do plano", classificada `conferência`; `python3 -m rsl projeto gerar --catalogo --gravar` para regenerar `guia/catalogo.md`. `README.md` (seção do Relato, linha 282, e tabela de `[gestao]`): `[relato] plano` e `[gestao] modelo_plano`. Partir da versão corrente.
- [ ] 3.3 Rodar `python3 -m rsl projeto validar --autoteste` e `python3 -m rsl projeto validar --tudo --sem-autoteste`, e commitar o bloco.
