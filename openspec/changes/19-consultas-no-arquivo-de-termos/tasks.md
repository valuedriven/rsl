## 1. Esquema e leitura do arquivo único

- [x] 1.1 `src/rsl/dominio/termos.py` (`T_TERMOS`): acrescentar `consultado_em`, `origem_da_consulta` (domínio `automática`/`manual`), `termos_localizados`, `termo_recomendado` e `recomendacao` (domínio `descritor`/`sinônimo`), antes dos campos do pesquisador; `termo_informado` não é campo (reprova como desconhecido). Pronto: `projeto mostrar --gramatica` mostra os campos no grupo do arquivo de termos.
- [x] 1.2 `src/rsl/termos/esquema.py`: retirar `T_RAIZ_CONSULTAS`/`T_CONSULTAS` e as mensagens `de_outro_lugar`; levar para a leitura do arquivo de termos a coerência `origem_da_consulta` ↔ `consultado_em` (hoje em `registro._le_consultas`). Pronto: sem grupo de registro de consultas na gramática.
- [x] 1.3 `src/rsl/termos/registro.py`: `le` lê só o texto do arquivo de termos e monta a mesma visão por termo (D2); retirar `_le_consultas`, `escreve_consultas`, o campo `consultas` de `Textos`/`Caminhos` e o marcador `_em` de dois arquivos; manter a derivação do `aceite_ReT = true` do termo sem sugestões. Pronto: `termos validar` lê o projeto de teste.
- [x] 1.4 `src/rsl/contexto.py` (`_texto_consultas`, `texto_validacao`, `caminhos_termos`, alvo `"consultas"` de `grava_varios`) e `src/rsl/config.py` (chave `consultas` de `[execucao]`): retirar o registro de consultas. Pronto: `[execucao] consultas` no `config.toml` reprova como chave desconhecida.
- [x] 1.5 Autoteste dos grupos `gramatica` e `configuracao` (`autoteste/gramatica.py`, `autoteste/configuracao.py` linhas do registro de consultas e de `grava_varios` com dois alvos): ajustar aos casos novos, com o caso de `termo_informado` desconhecido e o de `[execucao] consultas` desconhecida. `--grupo gramatica` e `--grupo configuracao` aprovados.
- [x] 1.6 Rodar o autoteste e commitar o bloco.

## 2. Gravação por bloco e consumidores

- [x] 2.1 `src/rsl/termos/registro.py`: editor de campos da consulta por bloco (D1) em `sincroniza_texto_termos`/`bloco_novo`, com remoção das continuações de lista em várias linhas e inserção canônica depois da linha `termo`, seguida, quando ausentes, de `termo_adotado = ""` (todo termo consultado) e `aceite_ReT = ""` (`aguarda_aceite`); `escreve` e `grava` passam a um arquivo (D4). Pronto: bloco sem mudança fica byte a byte.
- [x] 2.2 `src/rsl/termos/consistencia.py` (`_ARQUIVO_DO_REGISTRO`, dessincronia entre dois arquivos), `termos/validacao.py` (caminho do cabeçalho da listagem e `registro=` nas linhas 484, 563 e 1203, que passam a `[protocolo] termos`), `termos/decisao.py`, `termos/quadro.py`, `dados.py` (linha 368) e `avaliacao/registro.py` (origem e data da medida): retirar o registro de consultas. Pronto: `grep -rn "execucao.consultas" src` vazio.
- [x] 2.3 Autoteste do grupo `validacao` (`autoteste/entidades.py`: `dessincronia` sai ou passa a só quadro × arquivo; `gravacao_dos_termos` prova a consulta gravada sem tocar comentário, contagem e decisão, `termo_adotado = ""` no termo consultado (inclusive o sem sugestões) e `aceite_ReT = ""` só no que aguarda aceite, a lista em várias linhas e a segunda passada sem mudança, com o caso de controle que reprova sem o editor; `autoteste/validacao.py`: `R.Textos`/`R.Caminhos` de um texto, `_em`, `grava_varios`) e `autoteste/avaliacao.py` (linha 189). `--grupo validacao` e `--grupo avaliacao` aprovados.
- [x] 2.4 Rodar o autoteste e commitar o bloco.

## 3. Documentação

- [x] 3.1 `config.toml`: retirar `consultas` de `[execucao]` e o comentário; reescrever o comentário de `[protocolo] termos` (consulta e decisão no mesmo arquivo, campos do script, consulta manual e reconsulta). `README.md`: tabela de arquivos (linha do arquivo de termos; sem registro de consultas) e parágrafo do aceite. Skill `.agents/skills/estabelecer-controle-terminologico/SKILL.md`: tabela de campos (coluna do arquivo) e passos que citam o registro. `guia/conferencias_transversais.md` (linha da gramática) e, se gerado, o guia pelo comando que o gera.
- [x] 3.2 Rodar o autoteste e commitar o bloco.

## 4. Migração dos dados (passo do pesquisador)

- [x] 4.1 Script descartável na pasta de rascunho (D5), com o leitor do `main` para os dois arquivos atuais: grava os campos da consulta (e os `termo_adotado = ""`/`aceite_ReT = ""` ausentes) em cada tabela de `docs/protocolo/termos.toml` pelo editor do bloco 2 e confere que a visão lida depois é igual à de antes, termo a termo e campo a campo. Ensaio sem gravar, com o diff entregue ao pesquisador.
- [x] 4.2 Com a autorização do pesquisador: gravar o `termos.toml`, retirar `docs/execucao/consultas_terminologicas.toml`; `termos validar` mostra as mesmas contagens de antes (termos, aguardando consulta, sem aceite).
- [x] 4.3 Rodar o autoteste e commitar o bloco.

## 5. Correção da verificação

- [x] 5.1 Delta de `interface-de-comando`: `## MODIFIED Requirements` com "Convenção de nomes" inteiro, o cenário "Planilha de validação" sem o registro de consultas.
- [x] 5.2 `docs/protocolo/termos.toml`: preâmbulo de comentário igual a `CABECALHO_TERMOS`; dado TOML inalterado.
- [x] 5.3 `SKILL.md` do controle terminológico e `README.md`: a frase de `termos validar --gravar` inclui a regravação da consulta e `termo_adotado = ""`.
- [x] 5.4 `CAROS` sem o grupo do registro de consultas; docstring de `_ctx_temp` acertada.
- [x] 5.5 Rodar o autoteste e commitar o bloco.
