# Tasks

## 1. Código

- [x] 1.1 Em `src/rsl/busca/derivacao.py`, expor `termos_atingidos`: por faceta reconhecida,
  a lista dos termos da base que casam no título, no resumo e em cada palavra-chave;
  `facetas_atingidas` passa a ser o conjunto das chaves. Verificar: o casamento local continua
  com o mesmo resultado por faceta, agora com a evidência.
- [x] 1.2 Em `src/rsl/busca/sensibilidade.py`, inverter `titulo` e `ano` em `CAMPOS` e gravar
  cada faceta em sua própria linha, como chave pontuada: lista de termos na sugestão
  (`facetas.FCT1 = ["termo"]`) e booleano na classificação (`facetas.FCT1 = true`); tabela
  vazia continua `facetas = {}`. Verificar: o arquivo gerado traz `ano` antes de `titulo`, uma
  linha por faceta e lista, não tabela inline.
- [x] 1.3 Pré-preencher `facetas` das entradas sem `elegivel`, sem `facetas` e sem `nota` com a
  lista dos termos reconhecidos por `termos_atingidos`; deixar ausentes as demais; preservar
  `facetas` não vazia. Verificar: no autoteste, a faceta reconhecida traz o termo que casou e a
  entrada sem termo traz `{}`.
- [x] 1.4 Distinguir sugestão de classificação: `confere_facetas` aceita booleano ou lista de
  termos não vazios e recusa lista vazia, elemento não textual e outro tipo; `conta_lacuna` só
  conta entrada com booleano em todas as facetas; `tem_classificacao` (relato de chave que saiu
  da perda e `[[fora_da_amostra]]`) não conta a lista sozinha; `confere_composicao` só usa
  facetas booleanas. Verificar: entrada só com listas fica fora do denominador da lacuna e não
  é tratada como classificação.
- [x] 1.5 Atualizar o cabeçalho de `sensibilidade.py` e o comentário de `[analise]
  sensibilidade` em `config.toml`: a ordem dos campos, a lista de termos como sugestão e a
  regra de que ela não fecha a classificação.

## 2. Autoteste

- [x] 2.1 Em `src/rsl/autoteste/busca.py`, trocar o caso "entrada nova é gravada com
  `facetas = {}`" pela prova da sugestão: lista de termos não vazia, termo que casou presente,
  uma linha por faceta, `ano` antes de `titulo` e `facetas = {}` sem termo reconhecido.
  Verificar: o caso reprova se a sugestão voltar a gravar `true`.
- [x] 2.2 Provar que lista de termos não conta como classificação: fora do denominador da
  lacuna, fora de `[[fora_da_amostra]]` e do relato de chave que saiu da perda; booleano
  continua contando. Verificar: a regravação byte a byte continua passando.
- [x] 2.3 Provar a leitura: lista de termos válida é aceita; lista vazia, elemento não textual
  e texto solto saem com DADOS, nomeando a chave, a faceta e o domínio. Verificar: com
  `confere_facetas` desligada, a leitura passaria (o caso falharia).

## 3. Documentação

- [x] 3.1 Atualizar `README.md` (linha de `analise/sensibilidade_<base>.toml`), a skill
  `avaliar-busca`, `docs/glossario.toml` e `docs/procedimentos.md` onde mandam preencher
  `facetas` do zero, e corrigir a frase do README que ainda diz que o `resumo` só fica na
  entrada sem `elegivel`.
- [x] 3.2 Verificar com `grep -rn "o .resumo. só fica\|preencha elegivel e facetas" README.md
  docs .agents` que a redação antiga não aparece.

## 4. Migração e verificação

- [x] 4.1 Repreencher os quatro `analise/sensibilidade_<base>.toml` a partir da sugestão
  anterior (`true`, sem classificação humana): retirar as linhas de `facetas` das entradas da
  amostra sem `elegivel` nem `nota`, preservar `[[fora_da_amostra]]`, e rodar `conferencia
  sensibilidade` para cada base. Verificar: cada faceta reconhecida traz a lista dos termos,
  uma por linha, `ano` antes de `titulo`, e nenhuma classificação humana foi perdida.
- [x] 4.2 Rodar `python3 -m rsl dados conferir`, `python3 -m rsl projeto autoteste` e
  `openspec validate facetas-sugeridas-da-sensibilidade --strict`. Verificar: `dados conferir`
  OK e autoteste sem falha; registrar no resultado o código PARCIAL por casos não executados,
  se ocorrer. Resultado: `dados conferir` OK; autoteste com 1880 casos no resultado esperado e
  código PARCIAL por 9 casos não executados, sem falha; validação estrita OK. Observação: a
  change `orientacao-da-busca-e-escada-de-ajuste` alterou `docs/protocolo_busca.md`,
  `gramatica.py` e `leitura.py` no mesmo diretório de trabalho; a geração da amostra usou a
  chave `capacidade_triagem` acrescentada em memória na primeira execução, e nenhum arquivo da
  outra change foi editado por esta.
