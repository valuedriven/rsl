# Tarefas

Grupos do autoteste: `PYTHONPATH=src python3 -m rsl projeto validar --autoteste --grupo CHAVE`.
Até a 7.4, o `execucoes.toml` real ainda nomeia a expressão retirada: a conferência do
registro real fica reprovada até a migração, e os casos usam registros sintéticos. Regra de todo
bloco: nenhum literal `EB<dígito>` em `src/rsl/`; ids de expressão vêm da classe, da composição
ou do prefixo da gramática.

## 1. Classe declarada e álgebra pela contenção

- [x] 1.1 `docs/protocolo/expressoes_busca.toml`: `classe` em cada expressão; a conjunção das
  âncoras como única `geral`; as demais `complementar`; retirar a expressão com `(STR3 OR STR4)`,
  conforme design D5. Reescrever finalidade, modo, uso e notas conforme D4 e D6, sem percentual
  nos trechos que remetem à tabela. Pronto: `protocolo validar` lê o arquivo.
- [x] 1.2 `src/rsl/dominio/comum.py` e a gramática: campo `classe` com domínio `geral` |
  `complementar` e nomes por extenso; nome da perda da restrição. Saem `PAPEL_CONTROLE` e
  `EXPRESSAO_CONTROLE`. Pronto: grupo `gramatica`, cenários de "Classe obrigatória das
  expressões".
- [x] 1.3 `src/rsl/dominio/expressoes.py`: `papeis_das_expressoes` lê a classe (exatamente uma
  geral); `papeis` devolve âncoras, geral e complementares; `prova_da_composicao` prova contenção
  e satisfatibilidade (D2); `derivaveis` devolve as complementares. Saem os papéis executada,
  controle, específicas e gerais. Pronto: grupo `protocolo`, cenários de "Expressão geral
  declarada pela classe" e "Prova da composição pela contenção na geral", com o de "Número de
  complementares variável".
- [x] 1.4 Trechos pela classe: `src/rsl/dominio/expressoes.py` e `src/rsl/dominio/__init__.py`
  localizam o uso dos resultados e a nota da geral pelo id lido da classe; saem `TRECHO_USO_EB4`,
  `TRECHO_USO_EB5`, `TRECHO_NOTA_EB4` e as chaves `uso_eb*`/`nota_eb*`. Pronto: grupo
  `gramatica`, cenário "Trecho da geral pela classe".
- [x] 1.5 `src/rsl/config.py` e `src/rsl/dominio/questoes.py`: `projeto mostrar --configuracao`
  com a geral e as complementares, origem "protocolo (classe)". Pronto: grupo `configuracao`.
- [x] 1.6 Propagar a geral ao resto do projeto, antecipado da 7.1 para o autoteste aprovar a cada
  bloco: `docs/execucao/buscas/*/estrategia.toml` e a nota da ERIC em `adaptador.toml` sem passo
  de controle; `docs/gestao/avaliacao.toml` sem arestas nem componente da expressão retirada;
  `docs/execucao/buscas/*/sondagens.toml` conforme D5: as da antiga conjunção passam ao id da
  geral; as da expressão retirada que sustentam limite da base ficam, sem apontar para a geral;
  as demais saem só se não abrirem lacuna na sequência; nenhum id de sondagem se renumera. Regenerar procedimentos e
  `docs/relato/protocolo.md`. Não tocar em `execucoes.toml` (7.4). Pronto: o autoteste completo
  passa do portão do documento corrente; `projeto validar --dependencias` sem aresta para a
  expressão retirada.
- [x] 1.7 Rodar o autoteste completo e commitar o bloco.

## 2. Perda da restrição

- [x] 2.1 `src/rsl/busca/sensibilidade.py`, `sensibilidade()`: perda = registros únicos da geral
  fora de toda complementar, pela pertinência de `src/rsl/busca/derivacao.py`; só a geral é lida
  e conferida quanto à defasagem; sem complementar, DADOS; cabeçalho e mensagens pelo nome
  declarado. Pronto: grupo `indicadores`, "Amostra da perda da restrição".
- [x] 2.2 `confere_composicao` e a lacuna: elegível conferido contra a composição da geral.
  Pronto: grupo `indicadores`, cenários de "Elegibilidade coerente com a geral".
- [x] 2.3 `src/rsl/busca/simulacao.py`: diagnóstico e simulação sobre a perda; acréscimo à
  restrição; divergência por faceta não âncora `true` na classificação. Pronto: grupo
  `indicadores`, cenários de "Simulação da restrição ampliada" e "Facetas reconhecidas na
  amostra".
- [x] 2.4 Autoteste (`src/rsl/autoteste/indicadores.py`, `src/rsl/autoteste/sinteticos.py`): só a
  exportação da geral; o registro que satisfaz uma complementar fica fora da perda, e o caso
  reprova com a diferença antiga; defasagem só da geral. Pronto: grupo `indicadores`.
- [x] 2.5 Rodar o autoteste completo e commitar o bloco.

## 3. Recuperação, relatório, anatomia e fidelidade

- [x] 3.1 `src/rsl/busca/recuperacao.py` e `src/rsl/busca/derivacao.py`: só a geral; sem
  recuperação informativa; motivo "execução direta de complementar" no relato. Pronto: grupo
  `busca`.
- [x] 3.2 `src/rsl/busca/indicadores.py` e `src/rsl/relatorio.py`: sensibilidade = perda ÷ geral;
  leitura da faixa por D4; textos de alcance; integridade das complementares executadas; as
  mensagens nomeiam a expressão pelo id lido, sem literal. Pronto: grupo `indicadores`, cenários
  de "Leitura da faixa pela estimativa", com o desligado.
- [x] 3.3 `src/rsl/busca/anatomia.py`: níveis 1, 2, 3, 4 e X, com a geral no último. Pronto:
  grupo `busca`.
- [x] 3.4 `src/rsl/busca/fidelidade.py`: recebe uma complementar e recusa a geral com USO.
  Pronto: grupo `busca`, "Geral recusada".
- [x] 3.5 Rodar o autoteste completo e commitar o bloco.

## 4. Ensaio, registro e procedimentos

- [x] 4.1 `src/rsl/sementes.py` (`termos ensaiar`) e ajuda em `src/rsl/tabela_de_comandos.py`:
  geral e união das complementares, com as sementes que a restrição perderia. Pronto: grupo
  `sementes`.
- [x] 4.2 `src/rsl/busca/registro.py` e `src/rsl/busca/__init__.py`: `buscas validar` reprova a
  execução de expressão não declarada; `buscas importar` a recusa com USO. Caso em
  `src/rsl/autoteste/registros.py` que falha sem a guarda. Pronto: grupo `busca`.
- [x] 4.3 `src/rsl/adaptadores/procedimento.py`, `composicao.py`, `derivado.py` e `esquema.py`:
  bloco da geral sempre; bloco de complementar só onde o procedimento prevê o piloto de
  fidelidade; nada de controle. Pronto: grupo `procedimentos`.
- [x] 4.4 `src/rsl/avaliacao/registro.py`: nós e rótulos pela classe, sem id fixo. Pronto: grupo
  `avaliacao`.
- [x] 4.5 Rodar o autoteste completo e commitar o bloco.

## 5. Autoteste sem identificador fixo e guarda

- [x] 5.1 Fixtures de `src/rsl/autoteste/` (`interface.py`, `arquivos_protocolo.py`,
  `corpus.py`, `avaliacao.py`, `indicadores.py`, `garantia_leitura.py`, `zotero.py`,
  `derivado.py`, `procedimentos.py`, `protocolo.py`, `busca.py`): ids montados pelo prefixo da
  gramática ou lidos da composição sintética. Pronto: `grep -rnE 'EB[0-9]' src/rsl` vazio.
- [x] 5.2 `src/rsl/autoteste/nomes_antigos.py`: caso que reprova `EB<dígito>` literal em
  `src/rsl/`, e "expressão de controle" ou papel `controle` nas saídas, demonstrado com um literal
  plantado numa cópia. Pronto: grupo `nomes-antigos` aprova no projeto e reprova a cópia.
- [x] 5.3 Rodar o autoteste completo e commitar o bloco.

## 6. Deltas de limpeza das specs

- [x] 6.1 Para cada capacidade com `EB<dígito>` em `openspec/specs/` (`analise-da-sensibilidade`,
  `anatomia-da-perda`, `arquivos-do-protocolo`, `avaliacao-do-projeto`, `cobertura-por-base`,
  `complemento-dos-registros`, `derivacao-das-expressoes`, `engine-de-derivacao`,
  `geracao-das-strings`, `geracao-dos-procedimentos`, `gramatica-do-protocolo`,
  `interface-de-comando`, `leitura-do-protocolo`, `metadados-das-sementes`,
  `registro-das-execucoes`, `relatorio-de-indicadores`, `sondagens-por-base`,
  `vigencia-das-execucoes`): requisito ainda não coberto por esta change vai como MODIFIED no
  delta da capacidade (criado se não houver), com o id trocado pelo papel ("a geral", "uma
  complementar", "a complementar que exige todas as facetas"). O contrato não muda; título com id
  vai a REMOVED + ADDED. Pronto: `openspec validate 39-eb4-geral` aprova, e nenhum requisito com
  `EB<dígito>` fica fora de delta.
- [x] 6.2 Commitar o bloco.

## 7. Protocolo e passo do pesquisador

- [x] 7.1 `docs/protocolo/questoes.toml` (`questao_geral`, `estrutura`),
  `criterios_elegibilidade.toml`, `geral.toml`, `niveis_revocacao.toml` (P5),
  `fontes_informacao.toml`, `glossario.toml` e `analise.toml`, conforme D6, preservando a QER1
  do pesquisador. `config.toml` e `README.md` sem controle. Estratégias, avaliação, sondagens e
  nota da ERIC já vêm da 1.6. Regenerar `docs/relato/protocolo.md`. Pronto: `protocolo validar`
  aprova.
- [x] 7.2 Ensaiar a migração do registro (D5) numa cópia em `/tmp` e relatar o resultado de
  `buscas validar`.
- [x] 7.3 Rodar o autoteste completo e commitar o bloco.
- [ ] 7.4 Pesquisador: migrar o `execucoes.toml` de cada base conforme D5 (execuções da expressão
  retirada removidas; as da antiga conjunção passam ao id da geral), conferir com `buscas validar`
  e `indicadores gerar`, e commitar com a decisão na mensagem.

## 8. Correções da verificação

- [x] 8.1 Delta `analise-da-sensibilidade`: sem recusa de execução defasada na perda da restrição
  nem na simulação, coerente com "Defasagem registrada sem interrupção" (vigência): só a geral é
  lida e a defasagem vai ao relato.
- [x] 8.2 Nome "geral" na ajuda (`tabela_de_comandos.py`, "simula a restrição ampliada"), nas
  mensagens e saídas (`anatomia.py`, `cobertura.py`, `esquema.py`, `avaliacao/registro.py`) e em
  `CAUSA_PRESENTE` ("presente na geral"), com o delta `anatomia-da-perda` alinhado (REMOVED+ADDED
  para cenário renomeado); procedimentos regenerados.
- [x] 8.3 `config.toml` e `README.md` sem "expressão de controle" nem "executada" (pendência da 7.1).
- [x] 8.4 Deltas de limpeza, no padrão do bloco 6, das specs principais que citam "executada" ou a
  expressão de controle.
- [x] 8.5 Autoteste: caso de perda vazia que grava e relê o arquivo de sensibilidade e reprova sem
  `amostra = []`.
- [x] 8.6 Rodar o autoteste completo e commitar o bloco.

## 9. Segunda rodada da verificação e nenhum id de expressão em componente

- [ ] 9.1 Delta `derivacao-das-expressoes`: fidelidade sem recusa de execução defasada, coerente com
  a vigência (lê a geral e a complementar, relata a defasagem e prossegue); o requisito do autoteste
  prova que o comando não interrompe. REMOVED+ADDED com títulos novos.
- [ ] 9.2 `config.toml`: nenhum id de expressão; comentários pela geral, pelas complementares e pela
  perda da restrição, conforme o protocolo. O papel de cada expressão no cálculo vem do atributo
  `classe` dela; se algum parâmetro ou comentário de `config.toml` depender de expressão
  identificada por id, passar a lê-la pelo atributo.
- [ ] 9.3 Deltas: `Purpose` de `anatomia-da-perda` e de `analise-da-sensibilidade` e a linha de
  `INDEX.md` sem nome nem papel antigo.
- [ ] 9.4 Skills (`.agents/skills/`): nenhum id de expressão de busca nem papel antigo; redação por
  geral, complementares e perda da restrição.
- [ ] 9.5 Guarda `nomes-antigos`: estender a reprovação de `EB<dígito>` a `.agents/skills/`,
  `openspec/specs/`, deltas da change e `config.toml`, com prova de que reprova o literal plantado.
- [ ] 9.6 Rodar o autoteste completo e commitar o bloco.

## Workflow follow-up

- Arquivar conforme `OPENCODE.md`, "Git das changes". Depois da sincronização: `Purpose` de
  `analise-da-sensibilidade` para a perda da restrição, e `grep -rnE 'EB[0-9]' openspec/specs`
  vazio antes do commit.
- Mensagem do commit da decisão (skill `registrar-decisao`): alcance de escopo, de elegibilidade e
  de busca; classe declarada; o que não mudou (QER1–QER4, facetas, strings, sementes, valores).
