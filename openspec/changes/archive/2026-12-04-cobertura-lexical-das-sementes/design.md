# Design

## Context

Ver `proposal.md` — Why. O ensaio seco já lê título, palavras-chave e resumo da cópia local,
imprime os termos por semente e faceta e conta a composição da executada só pelo título e
pelos três campos. As âncoras já chegam do protocolo. O projeto distingue a aderência de
`aderencia medir` (recall, exige execução) da cobertura de `cobertura por base` (termos da
STR na string da base, sem execução).

## Goals / Non-Goals

**Goals:**

- Dar número agregado às composições âncora sem executar busca nem acessar rede.
- Manter o denominador do conjunto inteiro, como no teste de aderência, sem chamar a medida
  de aderência.
- Propagar o termo novo a ajuda, guia, skills e specs.

**Non-Goals:**

- Alterar `aderencia medir`, `aderencia diagnosticar`, o limiar ou o cálculo de indicadores.
- Criar indicador no dossiê ou no relatório.
- Aplicar flexão ou stemming ao casamento nesta primeira versão.

## Decisions

**D1. Critério e denominador.** A semente satisfaz a composição quando tem ao menos um termo
da STR de cada faceta exigida no título, nas palavras-chave ou no resumo; o denominador é o
conjunto inteiro de sementes, com a variante "só título". É o critério (a) escolhido pelo
pesquisador. *Alternativa recusada:* contar só as sementes alinhadas à faceta — mede
adequação do vocabulário ao conceito, não alcance; hoje os dois denominadores coincidem.

**D2. Composições lidas do protocolo.** O bloco calcula cada âncora sozinha e a conjunção de
todas as âncoras, a partir das facetas marcadas como âncora. Com o protocolo atual, produz
`FCT1` e `FCT1 AND FCT2`. *Alternativa recusada:* fixar `FCT1`/`FCT2` no código, que a spec
`derivacao-das-expressoes` proíbe.

**D3. Nome.** Nome canônico: **cobertura lexical das sementes pelas facetas âncora**. Termo
sintético para o bloco e para os demais artefatos: **cobertura lexical**. *Alternativas:*
"alcance lexical" evita a colisão com `cobertura por base`, mas é menos preciso; "aderência
lexical" foi recusada porque empresta o sentido de recall.

**D4. Casamento.** O mesmo do ensaio: frase inteira, sem distinguir acento nem caixa, sobre
os três campos. A medida é indício, não recall. *Alternativa adiada:* aplicar a flexão de
número; mudaria o resultado e exigiria requisito próprio.

**D5. Relato.** Lista as sementes que falham em cada composição, com marca de alinhada ou
não; diz que a medida não é a aderência de `aderencia medir` e não a compara ao limiar. Não
grava arquivo.

## Risks / Trade-offs

- **Casamento estrito subconta sinônimos e flexões** → o relato declara que é indício; a
  lista por semente mostra a evidência e permite conferência manual.
- **"Cobertura" colide com `cobertura por base`** → o nome sempre leva "das sementes" e o
  relato distingue as duas medidas.
- **Campo ausente reduz a taxa** → o ensaio já marca o campo ausente; o bloco informa quantas
  sementes têm campo ausente, para a taxa não ser lida como definitiva.
- **Leitura como recall** → a ressalva explícita no bloco e na ajuda, e a ausência de
  comparação com o limiar.

## Migration Plan

Sem migração de dados; a saída é só impressão. Atualizar ajuda, guia, skills e specs;
regenerar o bloco do catálogo com `catalogo gerar --gravar`; rodar o autoteste.
