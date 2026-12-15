# Tasks

## 1. Classificação das linhas do guia

- [x] 1.1 `guia/conferencias_transversais.md`: acrescentar a coluna `Na validação agregada` e preencher cada linha com a classificação do design (decisão 7); acrescentar as linhas `termos validar`, `projeto mostrar --falhas` e `projeto validar --tudo` (esta última só depois que o bloco 3 criar a opção: até lá, deixá-la para a 3.6); a linha de `termos validar` cita `termos validar --sem-consulta` só depois do bloco 2 (até lá, `termos validar`, marcada `não — aguarda --sem-consulta`). Pronto quando a tabela tem quatro colunas em todas as linhas.
- [x] 1.2 `src/rsl/catalogo.py`: em `le_guia`, ler da tabela de `SECAO_TRANSVERSAIS` uma estrutura por linha (citações da 1ª coluna, citações em crase da coluna "Quando executar", texto dessa coluna, valor da coluna nova). Manter `Guia.transversais` como está para as regras existentes, e expor as linhas num campo novo de `Guia`. Pronto quando `projeto gerar --catalogo --copia` termina como antes.
- [x] 1.3 `src/rsl/catalogo.py`, `REGRAS` e `confere`: regras `agregada_classe` (valor ausente, fora de `conferência`/`leitura`/`não — razão`, ou `não` sem razão), `agregada_gravar` (linha executada que cita `--gravar`) e `agregada_autoinclusao` (linha de `projeto validar --tudo` diferente de `não`), cada uma nomeando a linha. Pronto quando o guia da 1.1 passa sem problema.
- [x] 1.4 `src/rsl/catalogo.py`, `forma_guia`: acrescentar à gramática exibida a coluna nova e os três valores. Pronto quando `projeto mostrar --gramatica` a mostra.
- [x] 1.5 `src/rsl/autoteste/catalogo.py`, `casos` (`--grupo catalogo`): os quatro cenários de "Classificação das linhas do guia", cada um com a prova de que, desligada a regra (`_executa(desligadas=…)`), o caso falha.
- [x] 1.6 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 2. `termos validar --sem-consulta`

- [x] 2.1 `src/rsl/tabela_de_comandos.py`, `Comando("termos", "validar"…)`: opção `sem_consulta`, que não se combina com `gravar` nem com `versao` (USO); ajuda do comando. Pronto quando `termos validar --sem-consulta --gravar` sai USO.
- [x] 2.2 `src/rsl/termos/validacao.py`, `cmd_validar` (linha ~1055, `coleta_das_celulas(d, celulas, _rede(ctx))`): com `--sem-consulta`, não coletar; cada célula pendente sai como pendente, sem candidatos, com a indicação de que os instrumentos não foram consultados e a remissão a `termos sugerir`, também na forma `--json`. Pronto quando `termos validar --sem-consulta --copia` no projeto real dá a mesma listagem de `termos validar --copia` (hoje sem célula pendente).
- [x] 2.3 `src/rsl/autoteste/validacao.py` (`--grupo validacao`): os três cenários do delta `validacao-terminologica`, com uma rede que falha a qualquer requisição; provar que, se a coleta fosse feita, o caso falharia.
- [x] 2.4 `guia/conferencias_transversais.md`: a linha de `termos validar` passa a citar `termos validar --sem-consulta`, marcada `conferência`. Pronto quando `projeto gerar --catalogo` passa.
- [x] 2.5 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 3. Comando `projeto validar --tudo`

- [ ] 3.1 `src/rsl/tabela_de_comandos.py`, `Comando("projeto", "validar"…)`: opção-atributo `tudo` em `exclusivos` com `configuracao`, `dependencias` e `autoteste`; opção `sem_autoteste` restrita a `tudo`; ajuda do comando e da opção. Pronto quando `projeto validar --configuracao --sem-autoteste` sai USO e `projeto validar -h` mostra as duas.
- [ ] 3.2 `src/rsl/saida.py`, `QUANDO[Saida.PARCIAL]`, e a tabela de códigos do `README.md`: o texto do delta `interface-de-comando`.
- [ ] 3.3 Módulo novo `src/rsl/avaliacao/agregada.py`: a função de execução recebe as linhas do guia (bloco 1), as opções e um executor injetável `(argv) → (código, saída, segundos)`, cujo padrão é o subprocesso `sys.executable -m rsl` com a mesma raiz e o mesmo ambiente, em sequência e sem nova tentativa. Ela repassa `--copia`/`--json` só ao caminho que os aceita (`catalogo.Entradas.comandos`), pula o autoteste com `--sem-autoteste` e calcula o código por `mais_grave`, com PARCIAL quando há linha pulada. Inclui a tabela fechada `Saida → orientação` do design (decisão 4), que reprova na montagem um código sem entrada. Pronto quando, com um executor fixo, a função devolve a ordem e o código dos cenários de "Validação agregada".
- [ ] 3.4 `src/rsl/avaliacao/agregada.py`: forma textual nas cinco partes de "Relato orientado ao conserto" (o conserto vem das linhas cuja coluna "Quando executar" cita a citação reprovada, casando por caminho e atributo — design, decisão 9) e o documento `--json`. Saída da citação reprovada integral, com recuo; a da citação `conferência` aprovada, só na tabela.
- [ ] 3.5 `src/rsl/avaliacao/comandos.py`, `cmd_validar`: despachar `--tudo` para o módulo novo; erro de leitura do guia termina com o código da leitura, sem executar citação. Pronto quando `python3 -m rsl projeto validar --tudo --copia --sem-autoteste` roda no projeto real e termina PARCIAL (ou com o código mais grave de alguma reprovação real, que se relata).
- [ ] 3.6 `guia/conferencias_transversais.md`: linha `projeto validar --tudo` (quando executar: ao revisar o projeto inteiro; o que relata; `não — é a própria validação agregada`). Pronto quando `projeto gerar --catalogo` passa; se ele apontar o catálogo defasado, regenerar com `projeto gerar --catalogo --gravar` (arquivo de saída do guia, sem efeito sobre o projeto de revisão).
- [ ] 3.7 `src/rsl/autoteste/avaliacao.py`, caso novo no grupo `avaliacao` (registrar em `src/rsl/autoteste/__init__.py`): cenários de "Validação agregada" e de "Relato orientado ao conserto" com executores fixos sobre uma cópia em memória do guia, sem subprocesso. Provar que, se `--sem-autoteste` desse OK, o caso falharia.
- [ ] 3.8 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 4. Documentação

- [ ] 4.1 `.agents/skills/revisar-projeto/SKILL.md`, §2: a execução das conferências começa por `python3 -m rsl projeto validar --tudo` (com `--sem-autoteste` só para revisão rápida, que termina PARCIAL), e a lista do que roda está na coluna do guia. Manter a regra de relatar o que não rodou.
- [ ] 4.2 `README.md`: citar `projeto validar --tudo` onde se descrevem as conferências, se houver o trecho; senão, nada.
- [ ] 4.3 Rodar `python3 -m rsl projeto validar --tudo --copia` no worktree e anexar à mensagem do commit a linha de resultado (rodou, aprovou, reprovou, pulou). Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## Workflow follow-up

- Arquivamento conforme `OPENCODE.md`, "Git das changes": merge no `main`, exclusão do worktree e da branch.
