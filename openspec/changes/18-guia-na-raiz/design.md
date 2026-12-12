# Design

## Context

`catalogo.carrega` lê um só arquivo (a chave do guia em `[protocolo]`), separa o bloco entre
marcadores e conta os passos fora dele; a gramática do guia está no cabeçalho de
`src/rsl/catalogo.py` e em `projeto mostrar --gramatica`. `avaliacao/etapa.py` (~67) usa o guia
como evidência de M3/E1. O panorama lista como "conferências reprovadas" as `checagens` do
estado (`avaliacao/estado.py`), e `projeto atualizar` percorre as arestas de construção de
`docs/gestao/avaliacao.toml` cuja verificação está em `avaliacao/registro.py`
(`VERIFICACOES`, `COMANDOS`). O catálogo não é verificação desse registro, por isso não aparece
em nenhum dos dois.

## Goals / Non-Goals

**Goals:** saída de geração em arquivo próprio; catálogo defasado visível no estado do
projeto e regenerável por `projeto atualizar`.

**Non-Goals:** reescrever o conteúdo do guia; mudar as regras das conferências do catálogo.

## Decisions

1. **Seção `[guia]` com `pasta = "guia"`** e as chaves `fluxo`, `conferencias`, `indices`,
   `apoio` e `catalogo`, com nomes de arquivo `fluxo.md`, `conferencias_transversais.md`,
   `indices_localizacao.md`, `catalogo_de_apoio.md` e `catalogo.md`. A seção entra nas regras
   de pasta versionada e fechada (`config.py`, `ESQUEMA` e conferência das pastas).
2. **Catálogo em arquivo inteiro gerado.** Sem marcadores: a comparação é do arquivo inteiro
   com a geração. O cabeçalho do arquivo diz que é gerado. *Alternativa rejeitada:* manter
   marcadores num arquivo próprio — conferência a mais sem ganho.
3. **Leitura do guia em vários arquivos.** Os passos vêm só do `fluxo`; as citações, de todos
   os autorais, como hoje vêm do guia inteiro fora do bloco. `Entradas` passa a guardar os
   textos por chave; a linha citada nas mensagens diz o arquivo.
4. **Catálogo como verificação do registro da avaliação.** Nova verificação
   `catalogo_atual` em `avaliacao/registro.py` (executa a conferência do catálogo sem gravar;
   comando `projeto gerar --catalogo`), componente `GUIA` e aresta de construção
   `GUIA → CAT` com `acao = "regenerar"` e `comando = "projeto gerar --catalogo"` em
   `docs/gestao/avaliacao.toml`. Com isso, panorama, dossiê e `projeto atualizar` passam a
   relatar o catálogo pelo mecanismo que já usam. *Alternativa rejeitada:* lista paralela de
   "saídas de infraestrutura" no panorama — segundo caminho para o mesmo relato.
5. **Remissões entre os arquivos do guia** por chave (`[guia] indices`), não por caminho,
   como exige a regra de caminho só na configuração.

## Risks / Trade-offs

- [Aresta nova mudar o índice ou a cobertura do dossiê] → a verificação entra fora das
  seções pontuadas da rubrica, ou numa seção sem peso; conferir `projeto avaliar` antes e
  depois e relatar no commit.
- [Remissão esquecida à chave antiga] → `projeto validar --configuracao` já reprova a chave
  desconhecida e o caminho literal; rodar também `grep` pelo nome antigo do arquivo.
