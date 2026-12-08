# Tarefas

Os blocos 1 a 4 mudam código e os documentos que o código lê, e entram no mesmo commit
(design D5). O autoteste roda uma vez por bloco.

## 1. Gramática e leitores

- [ ] 1.1 Em `src/rsl/gramatica.py`: título da seção "Quadros terminológicos", forma `### QTn (FCTn)` e identificador `QTn`; coluna "Modo de execução" na tabela de expressões; rótulos do guia `Documento`/`Documentos`, que substituem `Fonte`/`Fontes`; parâmetro `capacidade_filtragem` (também em `PARAMETROS_DA_REGRA`); declaração dos papéis `executada` e `controle`, com a forma por extenso "expressão de controle". Fora de escopo: a coluna `Fonte` de `s1_colunas` do procedimento. Verificação: `gramatica mostrar` exibe as formas novas e não exibe `CTn`, `Fonte` nem `Execução`.
- [ ] 1.2 Leitores (`leitura.py`, `catalogo.py`, `coerencia.py`, `avaliacao/registro.py`, `avaliacao/rubrica.py`, `termos/validacao.py`): passam a usar as declarações de 1.1, sem literal repetido. O título antigo da seção, `### CTn`, a coluna "Execução" e `capacidade_triagem` no protocolo reprovam com PROTOCOLO_ILEGIVEL, nomeando a forma nova. `Fonte:` no guia reprova com DADOS. Verificação: com cópias do protocolo e do guia na forma antiga (via `RSL_CONFIG`), `documentos validar` e `catalogo gerar` saem com esses códigos.
- [ ] 1.3 Papel `sonda` → `controle` em leitura, contexto e configuração (`config.py`, `padroes.sonda` mantido na lista de chaves recusadas). Verificação: `configuracao mostrar` traz `controle: EB5`.

## 2. Parser e configuração

- [ ] 2.1 Em `src/rsl/__main__.py`: grupo `busca` → `base` (`iniciar`, `gerar`) e `triagem` → `filtragem` (`derivar`), com a ajuda, as descrições e a ajuda do topo ("Preparação da busca na base"). Verificação: `python3 -m rsl -h` lista `base` e `filtragem`; `busca gerar` e `triagem derivar` saem com USO.
- [ ] 2.2 Em `src/rsl/config.py`: `[saidas] ordem_triagem` → `ordem_filtragem` (`ordem_filtragem.csv`) e `capacidade_triagem` → `capacidade_filtragem`. As chaves antigas reprovam com CONFIGURACAO, nomeando a nova. Verificação: um `config.toml` de ensaio com a chave antiga sai com CONFIGURACAO.

## 3. Saídas

- [ ] 3.1 Trocar "sonda" por "expressão de controle" (texto) e `controle` (chave, JSON, identificador) em `src/rsl/busca/` (indicadores, recuperacao, sensibilidade, simulacao, composicao, anatomia, fidelidade, derivacao, registro, deduplicacao), `cobertura.py`, `sementes.py`, `procedimentos.py`, `relatorio.py`, `coerencia.py`, `sondagens.py` e `termos/tematres.py`, importando os nomes da gramática. "Sondagem" não muda. Verificação: `grep -rnwi sonda src/rsl --include=*.py | grep -v autoteste` não acha nenhuma ocorrência que nomeie o papel.
- [ ] 3.2 Indicador `volume_triagem` → `volume_filtragem` no relatório e nos textos da regra. Verificação: `indicadores gerar` sobre dados sintéticos do autoteste traz `volume_filtragem` e a origem da capacidade.

## 4. Autoteste

- [ ] 4.1 Atualizar os casos existentes que citam os nomes antigos (`autoteste/busca.py`, `indicadores.py`, `procedimentos.py`, `protocolo.py`, `configuracao.py`, `avaliacao.py`, `atualizacao.py`, `catalogo.py`, `interface.py`, `sementes.py`, `validacao.py`, `versao.py`, `lote.py`).
- [ ] 4.2 Em `autoteste/nomes_antigos.py`: `busca iniciar`, `busca gerar` e `triagem derivar` recusados com USO, com contraprova do canônico e com recusa desligada (o grupo `busca` reintroduzido numa cópia do parser faz o caso falhar).
- [ ] 4.3 Casos novos, cada um com a regra desligada fazendo o caso falhar: `### CTn`, título antigo da seção, coluna "Execução", `capacidade_triagem` (protocolo e `config.toml`), `[saidas] ordem_triagem`, rótulo `Fonte:` no guia; e a prova por construção do papel (o nome trocado numa cópia aparece na ajuda e no relatório sintético).
- [ ] 4.4 Verificação do bloco: `python3 -m rsl autoteste executar` sai com OK.

## 5. Documentos lidos pelo código (mesmo commit dos blocos 1 a 4)

- [ ] 5.1 `docs/protocolo_busca.md`: seção "Quadros terminológicos", `### QT1 (FCT1)` a `### QT4 (FCT4)`, coluna "Modo de execução", `capacidade_filtragem` e "sonda" → "expressão de controle" (inclusive "sonda de precisão" da EB1). "Triagem" fica só onde designa a fase do PRISMA, e cada troca de prosa se lista no relato para o pesquisador revisar. Verificação: `documentos validar` não reprova o protocolo.
- [ ] 5.2 `config.toml`: chaves e comentários (`capacidade_filtragem`, `ordem_filtragem`, "expressão de controle", `base gerar`). `docs/avaliacao.toml`: componentes `CT`/`CTn` → `QT`/`QTn`, nas arestas, nas âncoras e nos comandos citados. Verificação: `dependencias validar` e `projeto avaliar` sem reprovação nova.
- [ ] 5.3 `docs/procedimentos.md`: rótulos `Documento:`/`Documentos:`, `base iniciar|gerar`, `filtragem derivar` e "expressão de controle". Comentários de `buscas/<sigla>/adaptador.toml`, `estrategia.toml` e `sondagens.toml`, só fora do bloco de resultados selado. Verificação: `catalogo gerar` (sem `--gravar`) só aponta o bloco gerado como defasado.
- [ ] 5.4 Pedir ao pesquisador `base gerar --gravar` e `catalogo gerar --gravar`, para regenerar os `procedimento.md` e o bloco do catálogo. Verificação: `documentos validar` e `catalogo gerar` saem com OK.

## 6. Documentação, skills e specs

- [ ] 6.1 README, `OPENCODE.md`, `docs/glossario.toml` (`volume_filtragem`, "expressão de controle" e os conceitos correspondentes), `docs/plano.md` e as skills em `.agents/skills/` que citam `busca iniciar|gerar`, `triagem derivar`, "sonda", CT*n* ou o rótulo `Fonte:`. Verificação: `grep -rnwE 'busca (iniciar|gerar)|triagem derivar|sonda|CT[0-9n]' README.md OPENCODE.md docs .agents/skills` só acha "sonda" em nomes de change citados e "triagem" no sentido PRISMA.
- [ ] 6.2 Verificação final: `autoteste executar`, `documentos validar`, `dados validar` e `catalogo gerar` com OK; `openspec validate refatoracao-terminologica --strict` válido.

## Workflow follow-up

- Depois da sincronização das deltas, reescrever por edição direta as demais menções aos nomes antigos nas specs principais (cenários e requisitos não modificados por esta change), sem mexer nos requisitos de recusa de nomes antigos (design D1).
- `data/historico.md`, `data/pendencias.json` e os registros não se reescrevem.
- Commit, sincronização e arquivamento ficam a cargo do pesquisador.
