# Tasks

## 1. Protocolo e configuração

- [x] 1.1 Renomear `docs/protocolo_geral.md` para `docs/protocolo_busca.md` e trocar o título para `# Protocolo de busca`; verificar com `test -f docs/protocolo_busca.md` e `head -1 docs/protocolo_busca.md`, e confirmar que o arquivo antigo não existe.
- [x] 1.2 Substituir a tabela "Expressões de busca" pelas cinco colunas `ID | Expressão | Finalidade | Execução | Uso dos resultados`, com a linha da EB5 remetendo a `[padroes] sensibilidade`; verificar com `grep` do cabeçalho e das cinco linhas EB1–EB5 e com a ausência de `|` a mais ou a menos em cada linha.
- [x] 1.3 Substituir `### Notas explicativas` por `### Notas operacionais`, com a tabela de três linhas (EB1–EB3, EB4, EB5) e sem itens `- Nn —`; verificar com `grep -n '^### Notas operacionais'` e `grep -c '^- N[0-9]' docs/protocolo_busca.md` igual a zero.
- [x] 1.4 Atualizar a chave `protocolo` no `config.toml` para `docs/protocolo_busca.md`; verificar com `python3 -c "import tomllib; print(tomllib.load(open('config.toml','rb'))['protocolo'])"`.
- [x] 1.5 Atualizar o comentário e o valor de `[padroes] sensibilidade`, com a regra de decisão da EB4 (abaixo do primeiro limite, manter; acima do segundo, reconsiderar e possível emenda; entre os dois, inconclusivo); verificar que o comentário contém a regra e que o valor continua `[0.05, 0.15]`.

## 2. Gramática e leitor

- [x] 2.1 Atualizar `T_EXPRESSOES` para as cinco colunas e `S_NOTAS` para "Notas operacionais"; remover `F_NOTA` e `F_REF_NOTA` e ajustar a descrição da tabela; verificar com `python3 -m rsl documentos gramatica`, que deve exibir as cinco colunas e "Notas operacionais", sem o padrão de nota.
- [x] 2.2 Ajustar `leitura.expressoes()` para ler a composição na coluna 1, não extrair referências nem faixa das colunas de texto e usar `_parametro(ctx, params, "sensibilidade", None, "padroes.sensibilidade")`; remover `notas()`, o laço de notas citadas e as entradas `nota`/`faixa` de `locais`; verificar com `python3 -m rsl documentos conferir`, que deve terminar com OK.
- [x] 2.3 Verificar que `python3 -m rsl configuracao mostrar` exibe o protocolo em `docs/protocolo_busca.md` e `sensibilidade` com origem `padrão (config.toml)`, sem erro de leitura.

## 3. Autoteste

- [x] 3.1 Ajustar `src/rsl/autoteste/protocolo.py`: desempacotar as cinco colunas, trocar os casos de cabeçalho para o novo formato e para o antigo de três colunas, remover os casos de nota citada, faixa incoerente e limite único, e acrescentar a prova de que a faixa vem de `padroes.sensibilidade` e de que uma faixa declarada numa cópia do protocolo é ignorada; verificar que `python3 -m rsl projeto autoteste` não falha por "mutação não aplicada".
- [x] 3.2 Acrescentar, na verificação da configuração, o caso de `padroes.sensibilidade` com inferior maior ou igual ao superior, exigindo CONFIGURACAO; verificar com `python3 -m rsl projeto autoteste`.
- [x] 3.3 Rodar `python3 -m rsl projeto autoteste` e conferir que o resultado é OK, ou PARCIAL com os casos não executados e o motivo declarados; qualquer REPROVADO deve ser corrigido antes de seguir.

## 4. Remissões e documentação

- [x] 4.1 Atualizar `README.md`: o caminho na tabela de arquivos e a menção ao protocolo, inclusive a descrição "protocolo, estratégias de pesquisa"; verificar com `grep -n 'protocolo_busca' README.md` e a ausência de `protocolo_geral`.
- [x] 4.2 Atualizar as 27 remissões de `docs/procedimentos.md` para `docs/protocolo_busca.md` e trocar as referências a "§Notas explicativas" por "§Notas operacionais"; na tabela de índices, trocar "faixa nas notas explicativas citadas pela executada" por "`[padroes] sensibilidade` (`config.toml`)"; verificar com `grep -n 'protocolo_geral\|Notas explicativas\|notas explicativas' docs/procedimentos.md` vazio.
- [x] 4.3 Atualizar as quatro menções "protocolo, estratégias de pesquisa" em `docs/informacoes_gerais.md` para "protocolo de busca"; verificar com `grep -n 'protocolo de busca' docs/informacoes_gerais.md` e a ausência da forma antiga.
- [x] 4.4 Atualizar o caminho em `.agents/skills/destacar-termos-da-questao/SKILL.md`; verificar com `grep -n 'docs/protocolo_busca.md'` e a ausência de `docs/protocolo_geral.md`.
- [x] 4.5 Atualizar a `origem` da pendência corrente em `data/pendencias.json` para `docs/protocolo_busca.md`; verificar com `grep -n 'protocolo_busca' data/pendencias.json` e `python3 -m json.tool data/pendencias.json` sem erro.
- [x] 4.6 Buscar `protocolo_geral` e "protocolo, estratégias de pesquisa" fora de `openspec/` e confirmar que só restam ocorrências no histórico (`openspec/changes/archive/`) e no baseline (`openspec/specs/`), que o arquivamento atualiza; verificar com `grep -rn` e conferir a lista.
- [x] 4.7 Rodar `python3 -m rsl catalogo gerar`; se houver divergência no bloco gerado do guia, rodar `--gravar` e repetir até OK.

## 5. Integração

- [x] 5.1 Rodar `python3 -m rsl documentos conferir` e conferir OK.
- [x] 5.2 Rodar `python3 -m rsl dados conferir` e conferir OK.
- [x] 5.3 Rodar `python3 -m rsl projeto autoteste` e conferir OK, ou PARCIAL com a justificativa dos casos não executados.
- [x] 5.4 Rodar `openspec validate "protocolo-busca-cinco-colunas"` e `openspec validate "protocolo-busca-cinco-colunas" --strict`; ambos devem passar.
- [x] 5.5 Rodar `python3 -m rsl configuracao mostrar` e confirmar o protocolo, a origem de `sensibilidade` e a ausência de erro.

## Workflow follow-up

- Arquivar a change depois da revisão do projeto, com `openspec archive`.
- Verificar o resultado arquivado e a spec principal atualizada.
