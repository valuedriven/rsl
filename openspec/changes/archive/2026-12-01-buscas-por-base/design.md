# Design

## Context

Ver `proposal.md` (Why). Estado atual que condiciona a abordagem:

- A fonte de cada base é lida por `fonte.py` como um dicionário único (`fonte["dado"]`), com o
  esquema declarado em `gramatica.py`. O gerador (`procedimentos.py`), as conferências
  (`cobertura.py`, `dados.py`) e o registro (`sondagens.py`) consomem esse dicionário.
- O gerador já decide, em `_verifica_capacidades`, que capacidade cada parte da estratégia
  usa (campo da composição → `campo`; aspas ou termo composto → `frase`; `*` → `truncamento`;
  plural explícito → `numero`; campo de descritor → `vocabulario_controlado`; expressões →
  `execucao`; forma particionada → `particao`) e exige o estado `medido` declarado.
- Os resultados de sondagem estão em `data/sondagens.json`: BD1 tem 8, BD2 tem 11 e BD3 tem
  21; BD4 (BRAPCI) não tem nenhum.
- Medido sobre as quatro fontes vigentes em 2026-12-01: das 33 capacidades declaradas, 11 se
  dizem `medido` sem elemento medido. Quatro se apoiam em elemento `nao_verificado` (BRAPCI:
  frase, número, execução; ERIC: número) e passam a `nao_verificado`; sete se apoiam em
  elemento `oficial` (WoS: campo, filtros, truncamento; Scopus: campo, frase, filtros,
  truncamento) e passam a `documentado`.
- O projeto só usa a biblioteca padrão: `tomllib` lê TOML e não grava. Quem grava TOML hoje
  serializa por conta própria (`procedimentos._toml_texto`).

## Goals / Non-Goals

**Goals:**
- A pasta da base, com um arquivo por natureza, substitui o arquivo único sem mudar nenhuma
  consulta da WoS nem da Scopus.
- A situação, a citação e o estado deixam de ser transcritos: não há passo "levar o resultado
  à fonte".
- O resultado de sondagem não se edita à mão sem que a conferência perceba.

**Non-Goals:**
- Mudar o engine, a flexão, a composição ou a partição.
- Mudar a regra de uso das capacidades além de aceitar `documentado` (ver Riscos sobre
  `numero` e plural explícito).
- Criar portão de aprovação ou estado "pronto para execução".

## Decisions

### D1. Leitura une os três arquivos num dicionário só
`fonte.py` lê `adaptador.toml`, `sondagens.toml` e `estrategia.toml`, confere que cada tabela
está no arquivo que a gramática declara e devolve o mesmo `fonte["dado"]` de hoje, acrescido
dos resultados e dos campos calculados. Os consumidores não mudam de forma.
*Alternativa*: cada consumidor lê o seu arquivo. Rejeitada: espalharia a localização dos
arquivos por todo o código e mexeria no motor, contra o alcance decidido.

### D2. A gramática declara a distribuição das tabelas
Uma tabela `ARQUIVO_DA_TABELA` (tabela → `adaptador` | `sondagens` | `estrategia`) e os nomes
fixos dos quatro arquivos ficam em `gramatica.py`, uma vez. `[prosa]` se reparte por campo:
`notas_sintaxe` no adaptador; os demais na estratégia. `documentos gramatica` exibe um grupo
por arquivo.

### D3. Bloco de resultados delimitado e reescrito só ele
O `sondagens.toml` termina com:

```
# >>> resultados registrados — gravado por `sondagens registrar`; não editar
[[resultados]]
id = "sd1-2026-11-25"
sondagem = "SD1"
...
selo = "<sha256>"
# <<< fim dos resultados registrados
```

`sondagens registrar` lê o arquivo como texto, localiza os marcadores, reescreve só o trecho
entre eles com a serialização canônica e grava de forma atômica. O trecho anterior ao
marcador de início é preservado byte a byte, o que mantém os comentários e a formatação do
roteiro. É o mesmo padrão do bloco gerado do catálogo no fim do guia.
*Alternativas*: (a) reescrever o arquivo inteiro a partir do dado lido — perde os
comentários do roteiro, porque `tomllib` não os devolve; (b) arquivo de resultados separado
na pasta — contraria a decisão (a) do pesquisador, que quer o resultado junto do roteiro.

### D4. Selo do resultado
`selo` = SHA-256 da serialização canônica (JSON com chaves ordenadas, sem espaços, UTF-8) de
todos os campos do resultado menos `selo`. Não é mecanismo de segurança: é a garantia de que o
resultado só muda pelo comando, como o SHA-256 da exportação já faz. A migração calcula o
selo de cada resultado migrado.

### D5. Situação e estado calculados na leitura
Depois de ler os três arquivos, a leitura resolve, para cada elemento e regra com `sondagem`:
resultado vigente → leitura → `estado` da leitura → situação; `BDn/<id>` → citação. Para cada
capacidade: situação do elemento → estado (`medicao`→`medido`;
`oficial`/`secundaria`→`documentado`; demais iguais). `ESTADOS_ADAPTADOR` ganha
`documentado`; `_exige_capacidade` passa a aceitar `medido` ou `documentado`. A §1 exibe a
situação e o estado calculados; `situacao`, `citacao` e `estado` declarados onde são
calculados reprovam.

### D6. Conferências retiradas por construção
Saem: a reprovação do resultado "não incorporado", a de citação de elemento divergente do
resultado e a exigência de `citacao` na medição. Elas existiam para detectar a divergência
entre o resultado e a transcrição, e a transcrição deixa de existir. Os casos de autoteste
correspondentes passam a provar o cálculo (ver `sondagens-por-base`, cenário "Reprovação do
resultado não incorporado desligada").

### D7. Configuração
`[documentos] buscas = "buscas/{sigla}"` entra; `[documentos] procedimento`,
`[documentos] procedimento_fonte` e `[dados] sondagens` saem e reprovam com mensagem que
remete à chave nova, no mesmo mecanismo das chaves já retiradas. O grafo de
`docs/avaliacao.toml` (componente do procedimento, caminho
`docs/procedimentos_busca_{sigla}.md`) passa ao caminho novo; o arquivo é do pesquisador, e a
alteração é proposta a ele na tarefa correspondente.

### D8. Migração única por script descartável
Um script na pasta de rascunho, fora de `src/`: divide cada `docs/procedimentos/<sigla>.toml`
pelas tabelas de D2; retira `situacao`/`citacao` dos elementos com `sondagem` e `estado` das
capacidades; leva os resultados de `data/sondagens.json` ao bloco de cada base, com selo;
regenera os procedimentos e compara as consultas da §4 de WoS e Scopus com as atuais. Não
fica comando de migração (mesma decisão de `remocao-dos-aliases-de-transicao`: conferência
de transição não vira permanente).

### D9. Sete seções
Os títulos vão a `gramatica.py`. "Como executar", "Variantes previstas" e as notas de
execução passam da §4 à §6, antes das ressalvas; "Sondagens a executar" e "Sondagens
registradas" passam da §1 à §7; a §1 ganha a tabela de capacidades.

## Risks / Trade-offs

- [A ERIC fica bloqueada e não se desbloqueia só registrando] O gerador exige `numero` quando
  o plural é explícito, e o `numero` da ERIC se apoia na SD10, cujo resultado registrado é a
  leitura 2 (`nao_verificado`). → O pesquisador decidiu, em 2026-12-01, manter a regra: o
  plural explícito continua exigindo `numero`. A saída da ERIC é uma nova sondagem que meça a
  capacidade; a tarefa de migração relata o bloqueio.
- [A BRAPCI fica bloqueada] Sem nenhum resultado registrado, `frase`, `numero` e `execucao`
  caem a `nao_verificado`. → Pendência nova, ligada a PD10; o procedimento vigente da BRAPCI
  não se regenera até lá.
- [Prosa da BRAPCI afirma sondagem sem resultado] `[[sintaxe]]` da BRAPCI tem a nota "a
  sondagem SD2 registrada é inconclusiva", e não há resultado de BD4 em
  `data/sondagens.json`. → A migração não inventa o resultado; a nota é retirada ou corrigida
  com o pesquisador, e a pendência registra a SD2 como não executada (ou registrada fora do
  arquivo, se ele tiver o retorno).
- [Edição do bloco que preserva a sintaxe TOML] Uma escrita errada no bloco torna o arquivo
  ilegível. → Gravação atômica, releitura com `tomllib` antes de substituir, e autoteste com o
  arquivo de cada base.
- [Muitas specs tocadas por uma mudança de caminho] → Deltas mínimos; a varredura de citação
  de caminho antigo é feita uma vez, nas tarefas, e o resultado vai ao relato.

## Migration Plan

1. Implementar leitura, gramática, cálculo, registro e geração sobre cópias de teste.
2. Rodar a migração (D8) numa árvore de trabalho; conferir que as consultas da §4 de WoS e
   Scopus são iguais às atuais e relatar as diferenças de ERIC e BRAPCI.
3. Com o relato aprovado pelo pesquisador, gravar `buscas/<sigla>/`, retirar
   `docs/procedimentos/`, `docs/procedimentos_busca_*.md`, `data/sondagens.json` e o exemplo
   em `buscas/` (com confirmação, porque o exemplo é do pesquisador).
4. Reversão: os arquivos antigos ficam no controle de versão; reverter o commit restaura o
   estado anterior inteiro.
