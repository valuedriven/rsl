# Design

## Context

`catalogo.py` lê o guia, monta as visões por passo, por skill e por comando, a cobertura por
etapa e os passos sem apoio, confere citações, papéis e âncoras, e grava tudo num arquivo
separado. A conferência de defasagem compara o arquivo gravado com a geração. O guia é
localizado por `[documentos] guia` (change `caminhos-e-nomes-dos-artefatos`).

## Goals / Non-Goals

**Goals:** um só arquivo a consultar; parte gerada delimitada e conferida; guia mais curto.

**Non-Goals:** mudar o leitor do guia ou as regras de conferência; gerar o guia inteiro.

## Decisions

- **Bloco gerado no fim do guia, entre marcadores.** `<!-- catalogo: gerado por catalogo
  gerar --gravar; não editar -->` e `<!-- catalogo: fim -->`. A parte autoral é editada no
  lugar; a gerada, regenerada. Alternativas descartadas: (a) eliminar o arquivo gravado e
  deixar só a saída do comando — perde os índices reversos, que são o que o leitor consulta;
  (b) gerar o guia inteiro de uma fonte TOML — troca prosa legível por estrutura, contra o
  objetivo de leitura.
- **O leitor do guia ignora o bloco gerado.** Os índices citam skills e comandos; se o leitor
  os lesse, contaria citação que não é de passo. O bloco fica fora da leitura dos passos.
- **Defasagem conferida pelo bloco.** `catalogo gerar` regenera o bloco e compara com o
  gravado; marcador ausente, duplicado ou fora de ordem reprova com DADOS, nomeando o
  marcador. Gravação atômica: o guia inteiro é reescrito num temporário e renomeado; o texto
  fora do bloco tem de ser idêntico byte a byte ao lido.
- **Visão por passo e cobertura só na saída.** Imprimem-se em `catalogo gerar` e entram no
  `--json`; não se gravam. A contagem de passos continua no topo do bloco.
- **Contrato de forma em `documentos gramatica`.** A prosa "A forma deste guia é o contrato
  que o catálogo lê" vira seção da gramática, gerada da mesma constante que o leitor usa; o
  guia só remete a ela. Uma fonte para a regra, e não duas.

## Risks / Trade-offs

- [Edição à mão dentro do bloco se perde na regravação] → `catalogo gerar` reprova o bloco
  editado antes de qualquer regravação, nomeando o guia.
- [Enxugar a prosa apagar regra que só estava no guia] → cada parágrafo retirado é conferido
  contra a spec `catalogo-de-apoio` e a gramática; o que não estiver em nenhuma das duas fica.
- [Change `avaliacao-do-projeto` citava o catálogo] → artefatos já ajustados ao bloco gerado;
  ela se implementa depois desta.

## Migration Plan

1. Implementar a gravação por bloco e a conferência, com autoteste.
2. Gravar o bloco no guia, remover `docs/catalogo_de_apoio.md` com `git rm`.
3. Mover o contrato de forma para a gramática e enxugar a prosa.
4. Atualizar README e skills.

Reversão: `git revert`; o catálogo antigo se regenera da versão anterior do código.
