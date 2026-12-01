# Proposal

## Why

No guia de procedimentos (`docs/procedimentos.md`, M3/E1), o passo "Gerar as strings de busca
por faceta a partir do quadro terminológico" descreve, na sua linha "Ordem", o que o engine e
o adaptador de cada base fazem depois da STR visual. Isso é trabalho da geração dos
procedimentos de busca, que tem passo próprio. Esse passo, por sua vez, está depois de
"Montar o protocolo de revisão (IO 1)", longe das entradas que consome. O procedimento de
cada base lê as bases registradas no protocolo e as sementes atribuídas a cada base: a §5
lista as sementes da base, e `procedimentos iniciar` escreve `[[sementes]]` na fonte. Por
isso, a geração deve vir logo depois da definição das fontes e do conjunto-semente, nesta
ordem. O pesquisador decidiu que o conjunto-semente se produz antes dos procedimentos. O
conjunto-semente não pode vir antes das fontes, porque cada semente declara as bases em que
está.

## What Changes

- **Passo das STRs restrito ao quadro.** A linha "Ordem" fica só
  `quadro → strings gerar → strings gerar --gravar`. O trecho sobre engine, `[cobertura]
  derivacoes` e `[adaptador]` passa para o passo de geração dos procedimentos.
- **Passo de geração dos procedimentos reposicionado.** "Gerar o procedimento de busca de
  cada base a partir da fonte" passa a vir logo depois de "Definir conjunto semente" e antes
  de "Definir a ferramenta de gestão bibliográfica". A ordem em M3/E1 fica: fontes →
  conjunto-semente → procedimentos.
- **Abertura do guia.** A enumeração dos passos de adaptação segue a nova ordem: geração das
  STRs, definição do conjunto-semente, geração dos procedimentos de busca e sondagens de
  sintaxe. A contagem não muda.
- **Skill `gerar-strings-de-busca`.** A descrição do que o engine e o adaptador fazem depois
  da STR visual dá lugar a uma remissão ao passo seguinte (`gerar-procedimento-de-busca`).
  Ficam a afirmação de que a STR visual não é a string executável e a regra de que o
  pesquisador escreve a forma natural no quadro.
- **Skill `gerar-procedimento-de-busca`.** Passa a dizer que o passo pressupõe as fontes
  registradas no protocolo e o conjunto-semente definido, e que a alteração posterior de
  sementes exige regenerar o procedimento.
- **Skill `definir-conjunto-semente`, §9.** Alterar o arquivo de sementes depois de gerado o
  procedimento exige `procedimentos gerar --gravar` antes de `documentos conferir`.
- **Catálogo.** Regenerado por `catalogo gerar --gravar`. Como nenhum título de passo muda, a
  saída esperada é idêntica, o que a tarefa confere.

Fora do escopo: o código. Nenhum comando, spec ou conferência depende da posição de um passo
no guia (busca por títulos de passo em `src/`, `openspec/specs/` e `docs/avaliacao.toml`).
O `projeto panorama` infere etapa, não passo. A ordem do passo das sementes no guia não ganha
regeneração, porque na primeira passagem o procedimento ainda não existe.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

Nenhuma. A mudança é de documentação (guia e skills); nenhum requisito de spec muda, e a
change declara `skip_specs: true`.

## Impact

- `docs/procedimentos.md`: abertura, passo das STRs, posição do passo dos procedimentos e
  bloco do catálogo (regenerado).
- `.agents/skills/gerar-strings-de-busca/SKILL.md`,
  `.agents/skills/gerar-procedimento-de-busca/SKILL.md`,
  `.agents/skills/definir-conjunto-semente/SKILL.md`.
- Sem efeito em código, dados, protocolo ou procedimentos gerados.
