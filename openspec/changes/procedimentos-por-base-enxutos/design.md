# Design

## Context

O leitor da fonte lê `procedimento.toml` e, da mesma pasta, os fragmentos de nome fixo; o
gerador os insere em subseções fixas. O roteiro de sondagens escreve, para cada `[[sondagens]]`,
o bloco completo e, ao fim, o resultado vigente lido de `[dados] sondagens`.

## Goals / Non-Goals

**Goals:** um arquivo por base; procedimento gerado que se lê na execução sem rolar o que já
foi resolvido; nenhuma validação perdida.

**Non-Goals:** reescrever a prosa; mudar a forma das sondagens declaradas; mudar o formato do
registro das sondagens.

## Decisions

- **Prosa em `[prosa]`, com os nomes dos fragmentos.** Texto de várias linhas em string
  literal TOML (`'''`), para não escapar barra invertida nem aspas do markdown. Alternativa
  descartada: manter a pasta com um único `.md` de prosa por base — continua com dois
  arquivos e duas leituras, sem ganho. A leitura do campo reaproveita as regras do fragmento
  (título proibido, `####` só em `variantes`, `- Execução:` proibida, `PENDENTE` por linha),
  com a mensagem nomeando `[prosa].<campo>` e a linha dentro dele.
- **Arquivo e não pasta.** `procedimento_fonte = "docs/procedimentos/{sigla}.toml"`. Pasta
  antiga com o mesmo nome da sigla, deixada para trás, reprova em `documentos conferir`,
  nomeando a pasta, para que não haja duas fontes.
- **Sondagem registrada vira linha.** O critério é ter resultado registrado vigente em
  `[dados] sondagens`, não o estado do elemento: sondagem com leitura "Não verificado" também
  já foi feita, e a conclusão está na linha. O roteiro completo continua derivável da fonte,
  e `--sondagem SDn` o imprime sem gravar, para refazer.
- **Ordem do roteiro preservada.** As sondagens sem resultado seguem a ordem de `depende_de`
  e do `id`; a dependência de uma sondagem registrada aparece como "SDn (registrada)".
- **Migração por script de uso único, conferida por igualdade.** Antes da troca do leitor,
  gera-se o derivado de cada base; depois da migração, o derivado e as seções 2 a 6 do
  procedimento têm de ser idênticos byte a byte. A seção 1 muda só pela troca do roteiro das
  registradas pela tabela.

## Risks / Trade-offs

- [Markdown dentro de TOML é menos confortável de editar que um `.md`] → string literal de
  várias linhas, sem escape; fragmentos atuais têm no máximo 49 linhas.
- [Quem executa uma sondagem de novo não acha o roteiro no arquivo] → a tabela das
  registradas remete a `procedimentos gerar <sigla> --sondagem SDn`.
- [Correção de conteúdo desatualizado mudar procedimento sem decisão] → só se corrige
  instrução operacional (caminho, comando); o que toca expressão, critério ou variante vai à
  lista para o pesquisador.

## Migration Plan

1. Leitor e gerador aceitam o arquivo único, com autoteste; o derivado de referência é
   gravado em `tmp/`.
2. Migrar as quatro bases, `git rm` das pastas, `config.toml` atualizado.
3. Regenerar os procedimentos e conferir a igualdade com o derivado de referência.
4. Revisar o conteúdo migrado e relatar.

Reversão: `git revert`.
