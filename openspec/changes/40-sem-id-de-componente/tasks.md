# Tarefas

Até o bloco 13, o `execucoes.toml` real ainda cita sondagens na forma antiga: `buscas validar`
no registro real reprova por isso até a migração, e os casos usam registros sintéticos.

Grupos do autoteste: `PYTHONPATH=src python3 -m rsl projeto validar --autoteste --grupo CHAVE`.

Regras que valem para todos os blocos:
- id concreto é o prefixo de uma forma da gramática seguido de dígito;
- a forma da família (`FCTn`) é permitida, e `STRX` fica (D6);
- `docs/`, o registro e o histórico arquivado não se tocam;
- a guarda nova só entra no bloco 12. Até lá, a conferência é o grep do critério de pronto de
  cada tarefa.

## 1. Procedimento na forma PRD

- [x] 1.1 `I_PROC` (`dominio/procedimentos.py`) com o prefixo `PRD`. O degrau de precisão
  (`I_DEGRAU_P`) fica `P` (D7). Fixtures e casos que citam o procedimento pela forma antiga
  passam a montá-lo pelo prefixo. Caso novo: reprovar procedimento com `id` na forma antiga,
  nomeando a forma `PRDn`.
- [x] 1.2 Migrar os dados (D8). Ids de `docs/protocolo/procedimentos.toml`; referências a
  procedimento em `niveis_revocacao.toml` (`onde`), em `glossario.toml` e nas
  `docs/execucao/buscas/*/estrategia.toml`, distinguindo o degrau, que fica, pelo campo.
  Comentário de `config.toml`. Regenerar o protocolo legível, os procedimentos e o catálogo com
  `--gravar` neste worktree. Pronto:
  - `protocolo validar` aprova;
  - `projeto validar --dependencias` não reprova por forma;
  - os grupos `gramatica`, `protocolo` e `procedimentos` aprovam.
- [x] 1.3 Rodar o autoteste completo e commitar o bloco.

## 2. Sondagem na forma SND e retorno na forma RET

- [x] 2.1 `I_SD` (`adaptadores/esquema.py`) com o prefixo `SND`. A citação de sondagem em
  minúscula passa a derivar do prefixo, se ainda não deriva. O retorno de consulta ganha uma
  forma declarada (`RET`), e `_TOKEN_RELACAO` (`adaptadores/pasta.py`) e a descrição de
  `relacao` derivam dela (D2, D7). O degrau de revocação fica `R`. Fixtures que citam a
  sondagem, a citação ou o retorno passam a montá-los pelo prefixo. Caso novo: sondagem ou
  retorno na forma antiga reprova, nomeando a forma esperada.
- [x] 2.2 Migrar os dados (D8): `sondagens.toml`, `adaptador.toml` e `estrategia.toml` de cada
  base, com ids, `depende_de`, citações e relações. Os selos são recalculados pela função do
  código. Não tocar em `execucoes.toml` (bloco 13). Regenerar os procedimentos e o catálogo.
  Pronto:
  - `buscas validar` não reprova por forma de sondagem em nenhuma base;
  - os grupos `procedimentos` e `busca` aprovam.
- [x] 2.3 Conferência da gramática: nenhum prefixo serve a duas famílias. Caso que planta um
  prefixo repetido reprova. Pronto: grupo `gramatica`.
- [x] 2.4 Ensaiar numa cópia em diretório temporário a migração das citações de sondagem dos
  `execucoes.toml` e relatar o resultado de `buscas validar`. Apagar a cópia ao fim.
- [x] 2.5 Rodar o autoteste completo e commitar o bloco.

## 3. Formas na gramática e prefixos compostos

- [x] 3.1 `src/rsl/busca/registro.py`: `Identificador` da execução (`I_EX`), declarado junto
  das outras formas. O próximo id de execução passa a ser composto dele, sem `"EX"` literal
  (D2). Pronto: grupo `busca`, mais um caso que troca o prefixo numa cópia e registra a
  execução com o prefixo novo.
- [x] 3.2 Prefixo fixado sem número passa a vir do `Identificador`:
  - `avaliacao/registro.py`, em `_mesma_familia`;
  - `avaliacao/rubrica.py`, no conjunto de prefixos;
  - `coerencia.py:577`;
  - `termos/consistencia.py:207`;
  - metavars em `interface.py`.
  Mensagens com `STRX` literal passam a usar `ID_STR_EXCLUIDOS`: `coerencia.py`, `geracao.py`
  e `busca/recuperacao.py`. Pronto: grupos `avaliacao`, `coerencia`, `geracao` e `busca`.
- [x] 3.3 Rodar o autoteste completo e commitar o bloco.

## 4. Ajudas, mensagens, docstrings e config

- [x] 4.1 Trocar o exemplo de id concreto pela forma da família, composta do prefixo (D5):
  - ajuda em `tabela_de_comandos.py` (`--componente`, `--faceta`, `--execucao`);
  - mensagem em `avaliacao/comandos.py:1271`;
  - descrição de `relacao` em `adaptadores/esquema.py:456`;
  - `CABECALHO` de `busca/sensibilidade.py:49`;
  - descrição de `dominio/sementes.py:39`.
  Regenerar `guia/catalogo.md` com `projeto gerar --catalogo --gravar`, no worktree. Pronto:
  grupos `interface` e `catalogo`.
- [x] 4.2 Docstrings e comentários com id concreto, reescritos pelo papel:
  - `busca/sensibilidade.py:301`;
  - `dominio/sementes.py:104`;
  - `termos/registro.py:237`;
  - `avaliacao/registro.py:630`, `:654`;
  - `adaptadores/pasta.py:384`;
  - `dominio/controle_terminologico.py:32`;
  - `dominio/expressoes.py:223`.
  Comentário `P1..Pn` de `config.toml:117`. Pronto: `grep -rnE` com a união dos prefixos
  seguida de dígito, em `src/rsl` fora do autoteste e em `config.toml`, sai vazio.
- [x] 4.3 Rodar o autoteste completo e commitar o bloco.

## 5. Autoteste: helper e grupo busca

- [x] 5.1 `src/rsl/autoteste/__init__.py`: `ident(identificador, n)` generaliza `ident_eb`
  (D3), e os usos de `ident_eb` migram para ele.
- [x] 5.2 `src/rsl/autoteste/busca.py`: nenhum id literal com dígito, em nenhuma das famílias
  EX, BD, SE, FCT. Cada id é montado por `ident` ou lido da cópia, e isso inclui nomes de caso,
  mensagens esperadas e comentários. Pronto: grupo `busca` aprova, sem caso não executado, e o
  grep do arquivo sai vazio.
- [x] 5.3 Rodar o autoteste completo e commitar o bloco.

## 6. Autoteste: demais fixtures

- [x] 6.1 Mesmo tratamento da 5.2 em:
  - `corpus.py`, `indicadores.py`, `zotero.py`, `sinteticos.py`, `registros.py`;
  - `procedimentos.py`, `configuracao.py`, `validacao.py`, `entidades.py`, `avaliacao.py`;
  - `arquivos_protocolo.py`, `versao.py`, `dados.py`, `lote.py`, `atualizacao.py`.
  Pronto: grep sem achado em `src/rsl/autoteste`; os grupos de cada arquivo aprovam sem caso
  não executado novo.
- [x] 6.2 Rodar o autoteste completo e commitar o bloco.

## 7. Skills

- [x] 7.1 Reescrever pelo papel:
  - `.agents/skills/redigir-questoes-de-revisao`, `analisar-conteudo-dos-estudos`;
  - `definir-conjunto-semente`, sem perder a regra de sequência, que se diz pela forma;
  - `filtrar-estudos`, `sondar-base` (a sintaxe do retorno pela forma) e `avaliar-busca`;
  - `gerar-strings-de-busca`: o procedimento de busca por citação.
  Pronto: grep sem achado em `.agents/skills`.
- [x] 7.2 Rodar o autoteste completo e commitar o bloco.

## 8. Deltas: sondagens e procedimento

Regras para os blocos 8 a 11:
- MODIFIED copia o requisito inteiro e mantém o título de cada cenário;
- cenário com id no título vai em REMOVED+ADDED, com título novo;
- nenhum id concreto entra no texto novo;
- reescrita pelo papel conforme D4, sem mudar o comportamento descrito;
- formas renomeadas (D7): `SDn` vira `SNDn`, a forma do procedimento vira `PRDn` e o retorno de
  consulta vira `RETn`; os degraus `Pn` e `Rn` ficam.

- [x] 8.1 Deltas de `sondagens-por-base`, `estado-calculado-da-sintaxe`,
  `pasta-de-busca-por-base`, `adaptador-de-base` e `fonte-do-procedimento`. Pronto:
  - `openspec validate` aprova;
  - numa cópia em `/tmp`, a sincronização deixa essas specs sem id concreto;
  - a cópia é apagada.
- [x] 8.2 Rodar o autoteste completo e commitar o bloco.

## 9. Deltas: protocolo e interface

- [x] 9.1 Deltas de `leitura-do-protocolo`, `arquivos-do-protocolo`, `metadados-das-sementes`,
  `interface-de-comando` e `avaliacao-do-projeto`.
  - Os demais requisitos de `gramatica-do-protocolo` com id entram no delta que já existe,
    sem duplicar os dois que ele modifica.
  - Pronto como na 8.1.
- [x] 9.2 Rodar o autoteste completo e commitar o bloco.

## 10. Deltas: termos e strings

- [x] 10.1 Deltas de `validacao-terminologica`, `geracao-das-strings`, `gestao-dos-termos`,
  `flexao-dos-termos`, `cascata-dos-artefatos` e `engine-de-derivacao`. Pronto como na 8.1.
- [x] 10.2 Rodar o autoteste completo e commitar o bloco.

## 11. Deltas: busca e indicadores

- [x] 11.1 Deltas de `analise-da-sensibilidade`, `cobertura-por-base`,
  `geracao-dos-procedimentos`, `anatomia-da-perda`, `derivacao-das-expressoes`,
  `registro-das-execucoes` e `vigencia-das-execucoes`.
  - Pronto como na 8.1.
  - Também numa cópia sincronizada: nenhuma das 24 specs tem id concreto.
- [x] 11.2 Rodar o autoteste completo e commitar o bloco.

## 12. Guarda por família

- [x] 12.1 `src/rsl/autoteste/nomes_antigos.py`: a expressão da guarda passa a ser a união dos
  prefixos de todos os `Identificador`, incluídos os de execução e de retorno, na forma
  `\b(?:…)\d`, com os mais longos primeiro (D1). A mensagem nomeia a família.
  - Alvos: os da change 39, mais `src/rsl/autoteste`.
  - O desconto dos requisitos substituídos por delta é mantido.
- [x] 12.2 Casos: id plantado de cada família em cada alvo reprova (arquivo, linha, família);
  `FCTn` e `STRX` aprovam; dado em `docs/` não é examinado; requisito substituído por delta não
  reprova. Pronto: grupo `nomes-antigos`, com o repositório real sem achado.
- [x] 12.3 Rodar o autoteste completo e commitar o bloco.

## 13. Passo do pesquisador

- [x] 13.1 Pesquisador: migrar as citações de sondagem nos `execucoes.toml`, conforme o ensaio
  da 2.4, conferir com `buscas validar` e commitar.

## Workflow follow-up

- Arquivar conforme o `OPENCODE.md`, "Git das changes". Antes de `git worktree remove`, copiar
  a pasta arquivada para `openspec/changes/archive/` do repositório principal, porque ela é
  ignorada pelo git.
