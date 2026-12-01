---
name: destacar-termos-da-questao
description: "Destaca as palavras significativas da questão de revisão (M3/E1): extrai as expressões-chave e monta, por faceta, os termos e as linhas do quadro terminológico pela natureza do termo (termo livre, descritores correspondentes, sinônimos ou relacionados) nos três idiomas. Use ao criar, acrescentar, retirar, traduzir ou reorganizar termo de busca e vocabulário das facetas."
---

# Facetação e termos livres

Da questão de revisão saem as **expressões-chave**; de cada expressão-chave, um
**termo livre**, que é a unidade com que as expressões de busca se compõem. Esta
skill cobre a estrutura. A consulta a tesauro é outra: `estabelecer-controle-terminologico`.

## 1. Uma faceta por expressão-chave

Nesta revisão são quatro, e a sua natureza decide a arquitetura de busca:

| | Faceta | Papel |
| --- | --- | --- |
| 1 | Artefatos de representação e organização do conhecimento | **âncora** |
| 2 | Domínio educacional | **âncora** |
| 3 | Práticas do processo de ensino-aprendizagem | temática |
| 4 | Fatores situacionais | temática |

**Âncora é obrigatória em toda expressão.** As temáticas compõem as demais. Daí a
arquitetura de contenção `EB1 ⊆ EB2 ⊆ EB4`, `EB1 ⊆ EB3 ⊆ EB4` e `EB4 ⊆ EB5` — exigir
mais facetas restringe. "Geral" nomeia a composição, não o alcance: a expressão das
quatro facetas é a **mais restritiva**, e serve de sonda de precisão, nunca de critério
de exclusão.

## 2. Três linhas pela natureza do termo, três idiomas

Cada faceta tem uma tabela sob `### CTn (FCTn)` em `docs/protocolo_busca.md`,
com o cabeçalho `| Termo | pt | en | es |` e as linhas "Termo livre", "Descritores correspondentes" e "Termos sinônimos ou
relacionados" (`livre` · `descritores` · `relacionados`), em `pt`, `en`, `es`. A forma exata
está em `python3 -m rsl documentos gramatica`.

A linha **não é distância conceitual nem grau de confiança**: é a **proveniência do termo**,
declarada pelo pesquisador e, onde há validação, pela recomendação do script e pelo parecer
do ReT (`recomendacao` e `parecer_ReT`, no registro por termo de `termos validar`):

- **"Termo livre"** — termo das referências adotadas, ainda sem correspondência validada.
  É sempre decisão do ReT: a ferramenta não o recomenda, e o termo sem decisão **não tem
  linha imposta** (ausência de decisão não é decisão de termo livre).
- **"Descritores correspondentes"** — descritor num instrumento, com `ok` do ReT. É a
  única linha estrita: termo nela sem `ok` + `descritor` reprova, e termo com `ok` +
  `descritor` fora dela também.
- **"Termos sinônimos ou relacionados"** — termo da prática de busca, USE/UP (mesmo conceito,
  outro rótulo) ou TR (conceito relacionado, não sinônimo) de um descritor. É linha
  editorial; a validação que a contradiz é relatada, não reprovada. USE/UP e TR
  **recomendam** esta linha; TG e TE são vizinhos hierárquicos e não a recomendam.

**A linha recomendada não é imposta.** Sem parecer `ok`, nenhuma linha é afirmada; com `ok` +
`sinônimo`, a linha esperada é "Termos sinônimos ou relacionados"; com `ok` + `descritor`,
"Descritores correspondentes". "Termo livre" é reservado ao ReT.

**A autoridade não atravessa a língua.** O descritor confirmado em `pt` não autoriza a forma
em `en` ou `es`; cada idioma se valida no instrumento que o cobre. A fase de outros idiomas
de `termos validar --gravar` propõe candidatos na língua-alvo, mas não transfere a decisão
nem grava o quadro.

**Termo sem parecer não é "termo livre"** — inclusive o de instrumento manual ainda não
consultado, o que só tem a recomendação da máquina (`recomendacao`) e todo termo enquanto o
registro da validação não existe. Linhas de descritores e de sinônimos vazias significam "não
validado", não "inexistente". Mover um termo para "Descritores" sem `ok` + `descritor`
reprova em `documentos conferir`; mover para "Termo livre" ou para "Termos sinônimos ou
relacionados" é posição editorial, e a divergência é relatada. O mesmo termo não fica em
duas linhas do mesmo CT e idioma, nem repetido na mesma célula.

**As três linhas do quadro são vocabulário de busca, e a STR da faceta é a união delas**:
"Termo livre", "Descritores correspondentes" e "Termos sinônimos ou relacionados", nos
idiomas do protocolo, na ordem do quadro. Acrescentar termo em qualquer das três linhas muda
a STR da faceta; `documentos conferir` reprova a STR que não a reflita, e `termos validar
--gravar` a regrava (o detalhe termo a termo é de `strings gerar`). A STR é transformação
básica do quadro para validação visual, não string
executável. Não há mínimo de termos por STR: o tamanho resulta do quadro. Se um corte por
teto de caracteres voltar a ser necessário, decide-se sob este critério, por change.

A inclusão de termo recomendado é ato do pesquisador: `termos validar --gravar` só imprime
os candidatos de outros idiomas, com o tipo de relação e o grupo sugerido, e não os grava nem
preenche parecer. O agente edita o `.md` só com autorização expressa dele.

**Termos de desfecho não entram na string.** São escassos em título e resumo e derrubam a
sensibilidade sem ganho de precisão. Vão para faceta auxiliar local e para a extração.

Controle terminológico **paralelo**, e não substitutivo, entre Ciência da Informação
e Educação: as duas tradições nomeiam a mesma coisa de modos diferentes, e usar o
vocabulário de uma só perde recall na outra.

## 3. Desdobramento morfológico contra ampliação conceitual

A distinção mais importante desta skill.

| | Desdobramento | Ampliação |
| --- | --- | --- |
| O que é | variante de forma do mesmo conceito — plural, grafia, ordem das palavras | conceito que o vocabulário não cobria |
| Reversível | sim | não |
| Exige emenda no histórico (`data/historico.md`) | não | **sim** |
| Exige novo teste de aderência | não | **sim** |

Tratar ampliação como desdobramento é alterar o recorte sem registrar.

## 4. Quatro armadilhas medidas neste projeto

- **As regras de qualificação casam a FORMA, não o lema.** Acrescentar `taxonomies`
  reintroduziu nas strings um termo que a decisão havia excluído na forma singular.
  Todo acréscimo pergunta: existe regra de qualificação que devia alcançar esta
  forma e não alcança?
- **A redução ao singular é de EXIBIÇÃO, e vem depois da qualificação.** A string
  executada conserva os plurais, porque base que não lematiza perde registro se o
  plural sair. Inverter a ordem produziu lacuna de 84 termos entre quadro e strings.
- **Lista curada não lê as facetas.** Na base executada por consultas curadas uma a uma,
  todo acréscimo ao quadro exige revisitar aquela lista à mão: a regeração das STRs não a
  alcança.
- **Ensaio seco silencioso não é ensaio reprovado.** Um acréscimo conceitual pode não
  ser acionado por nenhuma das sementes — o ensaio nada diz sobre ele.

## 5. Depois de alterar

A ordem é a do README (Precedência): **quadro → `termos validar --gravar` (STR gravada; `strings gerar` detalha) → procedimentos de busca → `documentos conferir`**.
Altera-se o quadro, nunca a STR: a tabela de strings do protocolo é saída de geração.

1. Alterar o quadro terminológico do protocolo, sem pôr o mesmo termo em duas facetas.
2. Rodar `python3 -m rsl termos validar` e ler a seção das STRs: termos a acrescentar, a
   retirar e subsumidos; `strings gerar` detalha cada um, com o termo que o subsume. Depois,
   `termos validar --gravar`. A guarda é automática: `documentos conferir` reprova a STR
   diferente da gerada e o termo do quadro em duas facetas, e a gravação é recusada nesse
   caso. A regra de subsunção é a grafia exata, acento e hífen inclusive; o que ela não retira
   é decisão de forma da base.
3. Atualizar o procedimento de busca de cada base a partir das STRs regeradas, aplicando os parâmetros
   que ela declara (`gerar-procedimento-de-busca`):
   - retirar o subsumido do mesmo campo do termo que o subsume; o subsumido em campo
     próprio é aceito e relatado;
   - com `plural: explícito`, trazer as duas formas de número; com `pela lematização`, só a
     forma do quadro.
4. Com `teto de caracteres` numérico, particionar sem retirar termo a consulta que passar
   do teto. `documentos conferir` mede cada consulta e reprova a base que passar.
5. Rodar `documentos conferir` e ler também os relatos, que não reprovam: subsumidos por base, a maior
   consulta da base sem teto e termos numa só forma de número em procedimento de busca de plural explícito.

Depois, `elaborar-expressoes-de-busca` para recompor, e `registrar-decisao` para o histórico.
