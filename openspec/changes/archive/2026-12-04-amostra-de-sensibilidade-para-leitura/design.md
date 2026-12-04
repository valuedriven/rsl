# Design

## Context

`conferencia sensibilidade` grava a amostra da perda EB5 − EB4 em
`analise/sensibilidade_<base>.toml`. A regravação preserva a classificação pela chave de
deduplicação (`chave_dedup`: DOI normalizado ou `ti:` + título normalizado), hoje gravada no
campo `chave`. A BRAPCI não traz DOI na amostra, e ERIC, WoS e Scopus têm entradas sem DOI.
Por isso, o DOI não serve como chave sozinho.

## Goals / Non-Goals

**Goals:** ler e classificar cada entrada sem sair do arquivo; garantir por construção que o
resumo licenciado não chegue ao repositório.

**Non-Goals:** mudar a seleção ou a ordem da amostra; remover a visão de leitura em `tmp/`.

## Decisions

- **Chave calculada, não gravada.** A chave sai da mesma `chave_dedup`, aplicada a `doi` e
  `titulo` da entrada. Sem DOI, vale o título. `titulo` e `doi` são calculados, e o
  cabeçalho do arquivo diz que não se editam: editá-los muda a chave, e a regravação relata a
  classificação como saída da perda, como já faz. Alternativa descartada: DOI como única
  chave, que deixaria sem chave toda a amostra da BRAPCI.
- **`yes`/`no` (decisão do pesquisador).** Um vocabulário só: `sim`/`não` saem com DADOS,
  nomeando os valores aceitos. Não há leitura dupla, como nas renomeações anteriores do
  projeto.
- **Resumo como apoio transitório.** O resumo existe no arquivo só enquanto a entrada não está
  classificada. Duas garantias, uma em cada ponta:
  - na leitura, entrada classificada com `resumo` sai com DADOS, e a classificação não entra
    em número nenhum enquanto o resumo estiver lá;
  - no versionamento, `dados conferir --indice` lê o blob do índice (`git show :<caminho>`)
    e o gancho de pre-commit recusa o commit.
  Consequência aceita: um arquivo com qualquer entrada sem classificar não se versiona. O
  histórico do juízo começa quando a amostra inteira está classificada, ou quando o
  pesquisador apaga o resumo das entradas que restam.
- **Gancho versionado, ativação local.** `.githooks/pre-commit` fica no repositório. A
  ativação (`git config core.hooksPath .githooks`) é configuração do clone e cabe ao
  pesquisador. O README registra o comando.
- **Migração única por script de tarefa**, não por `conferencia sensibilidade`. Essa
  conferência recusa a execução defasada antes de gravar, e a Scopus está defasada. O script
  lê cada arquivo, calcula a chave de cada entrada, confere que é a mesma do campo `chave`
  antigo (e reprova se não for), converte `sim`→`yes` e `não`→`no` e regrava na ordem nova. Na
  entrada sem `elegivel`, acrescenta `palavras_chave` e `resumo` do cache das exportações. O
  número de entradas e de cada valor de `elegivel`, antes e depois, se confere por contagem.

## Risks / Trade-offs

- [O gancho se contorna com `git commit --no-verify` ou se não for ativado] → a leitura
  recusa a entrada classificada com resumo, e `dados conferir --indice` pode rodar à mão.
  O limite fica declarado no README.
- [Arquivo grande, com o resumo de toda a amostra] → só enquanto a classificação durar. O
  arquivo versionado volta a ser curto.
- [Título editado por engano muda a chave] → o relato da regravação nomeia a classificação
  que "saiu da perda", e nada se perde em silêncio.
