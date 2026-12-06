# Tarefas

## 1. Leitor e gramática

- [x] 1.1 `src/rsl/gramatica.py`: rótulos `Fonte`, `Fontes`, `Script`, `Scripts`, `Skill`, `Skills`, `Apoio`, `Ordem` (saem os dois "principal"), com as descrições de script dizendo item em uma linha, primeiro trecho em crase como comando e prefixo opcional; o item aninhado `    - <item>` no contrato exibido por `gramatica mostrar`.
- [x] 1.2 `src/rsl/catalogo.py` (`le_guia`, `citacao`): subitem com lista de itens (valor na linha e itens aninhados em quatro espaços); continuação ligada ao último item; linha sem rótulo no nível do subitem como subpasso (rótulo = texto antes do primeiro `:` com até duas palavras e sem crase); DADOS para item sem rótulo acima e indentação fora dos níveis; em item de script, só o primeiro trecho em crase é citação, com ou sem `python3 -m rsl`. Atualizar a docstring da gramática de leitura.

## 2. Conferências e saída

- [x] 2.1 Retirar as conferências de papel, de passo com duas principais, de âncora de skill, de subordinada e de âncora de comando, e a leitura da tabela "Papel das skills" e da subseção "Skills subordinadas"; skill órfã passa a ser só "não citada em nenhum passo"; comando transversal pode ser citado em passo. Índices do bloco gerado e `--json` sem papel nem principal/apoio, listando os passos que citam; visão por passo e `--json` com os subpassos; a cobertura aceita o subpasso.
- [x] 2.2 `src/rsl/autoteste/catalogo.py`: tirar os casos de papel e de âncora; casos novos, cada um falhando com a regra desligada — itens aninhados sob `Skills:` citados; texto livre aninhado sob `Fontes:` aceito; linha sem rótulo lida como subpasso, fora da contagem e cobrindo o passo; rótulo de duas palavras fora da lista e `   - Scripts:` (três espaços) reprovam com DADOS; `Skill principal:` reprova como rótulo fora da gramática; crase da descrição (`--gravar`) não é citação; citação sem prefixo reconhecida; continuação de item de script reprova. Verificação: `python3 -m rsl autoteste executar` sai com 0.

## 3. Guia

- [x] 3.1 `docs/procedimentos.md`: `Skill principal:` → `Skill:` e `Script principal:` → `Script:`; retirar a seção "Papel das skills" e a subseção "Skills subordinadas" e o parágrafo da introdução que remete a elas; corrigir `   - Scripts:` (três espaços). As duas linhas sem rótulo em "Realizar teste de aderência" passam a ser subpassos e cobrem o passo. Depois, `python3 -m rsl catalogo gerar --gravar` e `catalogo gerar` sem divergência.
