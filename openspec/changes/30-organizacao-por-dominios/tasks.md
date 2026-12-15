# Tasks

Regra de todos os blocos: mover sem módulo de transição nem reexportação (design, riscos);
atualizar `modulo` em `src/rsl/tabela_de_comandos.py` para cada comando movido; nenhum
comportamento muda. Começar cada bloco com `git merge main` no worktree.

## 1. Mapa e conferência

- [ ] 1.1 `src/rsl/dominios.py` (novo, suporte): tabela do design D1 (nome, pasta, passos do RS Banyan, dependências permitidas), lista fechada do suporte e do núcleo (D3). Pronto quando a importação não tem efeito.
- [ ] 1.2 `src/rsl/autoteste/dominios.py` (novo), registrado em `autoteste/__init__.py` no grupo `interface`: import fora do mapa (inclusive dentro de função), submódulo de outro domínio, suporte ou núcleo importando domínio, ciclo no mapa. Cada caso com módulo sintético ou cópia do mapa, controle que não reprova e prova com a conferência desligada. A dimensão "módulo fora do mapa" fica para o bloco 8 (design D4).
- [ ] 1.3 `tabela_de_comandos.py`, `projeto mostrar`: opção-atributo `dominios` em `exclusivos`; handler em `avaliacao/comandos.py` que lê `dominios.py`. Caso no grupo `interface` para os cenários de "Mapa exibido".
- [ ] 1.4 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 2. Núcleo e suporte sem dependência de domínio

- [ ] 2.1 `src/rsl/identidade.py` (núcleo): `normaliza` e `nome_arquivo` de `dominio/comum.py`, `chave_dedup` de `busca/registro.py` (sem mudar a regra); retirar o alias `busca/anatomia.normaliza_doi`. Grupos `sementes` e `busca`.
- [ ] 2.2 `dominio/esquema.py` → `src/rsl/esquema.py` (suporte); `origem_padrao` → `config.py`. Grupo `gramatica`.
- [ ] 2.3 `config.py:455` e `contexto.py` (`arquivo_da_base`, `caminhos_termos`, `texto_validacao`, `zotero`): tirar os imports de `adaptadores`, `termos` e `busca` (design D5). Grupos `configuracao` e `zotero`.
- [ ] 2.4 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 3. questao, criterios, controle_terminologico

- [ ] 3.1 `dominio/questoes.py` → `questao/`; `dominio/criterios.py` → `criterios/`. Grupo `protocolo`.
- [ ] 3.2 `termos/*`, `dominio/termos.py`, `dominio/controle_terminologico.py` → `controle_terminologico/`; trazer `geracao.nucleo`/`esperada` e `cobertura._mesmo_termo`/`_radical_alcanca` como interface pública (D5). Grupos `validacao` e `versao`.
- [ ] 3.3 Carga do protocolo (D5): decidir o registro pela raiz de composição; se não couber sem exceção no mapa, parar e relatar.
- [ ] 3.4 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 4. fontes

- [ ] 4.1 `fontes/sementes/`: `dominio/sementes.py`, `sincronizacao_sementes.py`, `consulta_de_itens.py`, regra do conjunto-semente de `dominio/fontes.py`. Grupos `sementes` e `zotero`.
- [ ] 4.2 `fontes/bases/`: de `adaptadores/`, o que lê `adaptador.toml` e `sondagens.toml` (`pasta.py` dividido por arquivo, `esquema.py`, `capacidades.py`, `leitores.py`) e `sondagens.py`; `fontes/` com a tabela de bases de `dominio/fontes.py`. Grupos `procedimentos` e `lote`.
- [ ] 4.3 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 5. expressoes

- [ ] 5.1 `dominio/expressoes.py`, `geracao.py` (menos o núcleo) e `sementes.py` (`termos ensaiar`) → `expressoes/`. Grupos `geracao` e `sementes`.
- [ ] 5.2 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 6. busca

- [ ] 6.1 Restante de `adaptadores/` (`composicao`, `selecao`, `procedimento`, `derivado`, `inicio`, parte de estratégia de `pasta`), `cobertura.py`, `sincronia.py` e `busca/{registro,execucao,importacao,copias,complemento}` → `busca/`. Grupos `procedimentos`, `derivado` e `busca`.
- [ ] 6.2 `busca/avaliacao/`: `indicadores`, `recuperacao`, `anatomia`, `sensibilidade`, `fidelidade`, `simulacao`, `derivacao`, `dominio/revocacao.py`. Grupo `indicadores`.
- [ ] 6.3 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 7. estudos, selecao, protocolo, relato, projeto

- [ ] 7.1 `busca/deduplicacao.py` → `estudos/`; `auditoria_corpus/` → `selecao/`. Grupos `corpus` e `contagem`.
- [ ] 7.2 `protocolo/`: carga, `dominio/procedimentos.py`, `dominio/instrumentos.py`, `protocolo validar`. `relato/`: `protocolo_legivel.py`. `projeto/`: `avaliacao/*`, `catalogo.py`, `relatorio.py`. Grupos `protocolo`, `avaliacao` e `catalogo`.
- [ ] 7.3 Dissolver `coerencia.py` e `dados.py` pelos donos (D5); remover `dominio/`. Grupos `protocolo` e `dados`.
- [ ] 7.4 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 8. Fechamento

- [ ] 8.1 `autoteste/dominios.py`: dimensão "módulo fora do mapa", com prova. Retirar `autoteste/direcao.py`, `autoteste/adaptadores.py` e a primeira conferência de `autoteste/dominio_do_protocolo.py`, levando os seus defeitos para casos de `dominios.py`.
- [ ] 8.2 `README.md` §Mapa: citar `projeto mostrar --dominios` para os domínios; skills que citam caminho de `src/rsl` passam ao novo caminho (`grep -rn 'src/rsl' .agents/skills`).
- [ ] 8.3 Rodar `python3 -m rsl projeto validar --tudo --copia` e `python3 -m rsl projeto validar --autoteste`; commitar o bloco.

## 9. Specs por domínio

- [ ] 9.1 `git mv openspec/specs/<cap> openspec/specs/<domínio>/<cap>`: controle_terminologico (gestao-dos-termos, validacao-terminologica, flexao-dos-termos); expressoes (geracao-das-strings, engine-de-derivacao); fontes (adaptador-de-base, sondagens-por-base, estado-calculado-da-sintaxe, metadados-das-sementes); busca (pasta-de-busca-por-base, fonte-do-procedimento, geracao-dos-procedimentos, cobertura-por-base, registro-das-execucoes, vigencia-das-execucoes, complemento-dos-registros, relatorio-de-indicadores, analise-da-sensibilidade, anatomia-da-perda, derivacao-das-expressoes); estudos (controle-de-duplicatas); selecao (fluxograma-prisma); protocolo (leitura-do-protocolo, arquivos-do-protocolo); relato (protocolo-legivel); projeto (avaliacao-do-projeto, panorama-do-projeto, cascata-dos-artefatos, catalogo-de-apoio, validacao-agregada); suporte (interface-de-comando, organizacao-por-entidades, cache-local, gravacao-das-fontes, acesso-ao-zotero, gramatica-do-protocolo).
- [ ] 9.2 `openspec/specs/INDEX.md` agrupado por domínio; `openspec validate --specs` sem erro.
- [ ] 9.3 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## Workflow follow-up

- Arquivamento conforme `OPENCODE.md`, "Git das changes": merge no `main`, exclusão do worktree e da branch.
- Fica para change própria: dividir `leitura-do-protocolo` e `interface-de-comando` pelos domínios (REMOVED+ADDED); unificar a normalização do DOI.
