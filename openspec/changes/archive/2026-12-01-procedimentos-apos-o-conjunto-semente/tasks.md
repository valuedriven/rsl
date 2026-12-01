# Tasks

## 1. Linha de base

- [x] 1.1 Antes de qualquer edição, rodar `python3 -m rsl catalogo gerar`, `python3 -m rsl documentos conferir` e `python3 -m rsl projeto autoteste` e anotar, na conversa, as reprovações já existentes. Verificar que a linha de base ficou registrada para comparar com a da tarefa 4.1

## 2. Guia de procedimentos

- [x] 2.1 Em `docs/procedimentos.md`, passo "Gerar as strings de busca por faceta a partir do quadro terminológico": reduzir a linha "Ordem" a `quadro → strings gerar → strings gerar --gravar`. Verificar que o passo não cita mais engine, `[cobertura] derivacoes` nem `[adaptador]`
- [x] 2.2 Mover o passo "Gerar o procedimento de busca de cada base a partir da fonte (adaptação do projeto)", com todos os subitens, para logo depois de "Definir conjunto semente" e antes de "Definir a ferramenta de gestão bibliográfica". Acrescentar ao passo o trecho sobre engine e adaptador retirado em 2.1 (design, decisão 2). Verificar, pela ordem dos títulos em M3/E1, a sequência fontes → conjunto semente → procedimento → ferramenta, sem mudança de título
- [x] 2.3 Reordenar, na abertura do guia, a enumeração dos passos de adaptação: geração das STRs, definição do conjunto-semente, geração dos procedimentos de busca e sondagens de sintaxe. Verificar que a contagem (63 + 4 = 67) não mudou

## 3. Skills

- [x] 3.1 Em `.agents/skills/gerar-strings-de-busca/SKILL.md`, substituir a descrição do que o engine e o adaptador fazem depois da STR visual por remissão ao passo de geração dos procedimentos (`gerar-procedimento-de-busca`). Manter que a STR visual não é a string executável e que o pesquisador escreve a forma natural no quadro. Verificar que a skill não descreve mais a escolha de classes nem as capacidades por base
- [x] 3.2 Em `.agents/skills/gerar-procedimento-de-busca/SKILL.md`, declarar que o passo pressupõe as fontes registradas no protocolo e o conjunto-semente definido, e que a alteração posterior de sementes exige regenerar o procedimento. Verificar que a ordem declarada na skill começa nas STRs gravadas e é coerente com a do guia
- [x] 3.3 Em `.agents/skills/definir-conjunto-semente/SKILL.md` §9, acrescentar que alterar o arquivo de sementes depois de gerado o procedimento exige `python3 -m rsl procedimentos gerar --gravar` antes de `documentos conferir`. Verificar que o comando citado existe (`python3 -m rsl procedimentos gerar -h`)
- [x] 3.4 Procurar, nas skills e no `README.md`, citações que dependam da posição dos passos movidos ("passo seguinte", "passo anterior", "depois de montar o protocolo") e ajustar o que houver. Verificar com `grep` que não resta citação dependente da posição antiga

## 4. Catálogo e conferências

- [x] 4.1 Rodar `python3 -m rsl catalogo gerar` (ensaio). Se houver diferença, explicá-la antes de gravar. Depois, rodar `python3 -m rsl catalogo gerar --gravar`, `python3 -m rsl documentos conferir` e `python3 -m rsl projeto autoteste`. Verificar que as reprovações são só as da linha de base de 1.1 e que o texto do guia fora do bloco do catálogo é o editado em 2.x

## Workflow follow-up

- Arquivar a change depois da revisão do pesquisador (`openspec archive`).
