# Design

## Context

Ver `proposal.md`. A trava atual (`etapa1`/`etapa1_bloqueia` em `termos/validacao.py`) só
considera a consistência do quadro e a célula pendente. A padronização (`termos/padronizacao.py`)
só propõe. A edição do quadro já existe para adoção e duplicata (`termos/quadro.py`,
`edita_protocolo`, `sincroniza_sem_busca`), com releitura do protocolo antes de gravar.

## Goals / Non-Goals

**Goals:** um único predicado de bloqueio, igual ao que a listagem põe nos Blocos 1 e 2;
`termos padronizar` reaproveitando a edição do quadro e a regeneração das STRs já existentes.

**Non-Goals:** aplicar hífen ou forma igual entre idiomas; transferir a consulta da forma
flexionada para a forma base.

## Decisions

- **Trava calculada da listagem, por subbloco.** A trava sai das mesmas ocorrências que a
  `Arvore` põe nos Blocos 1 e 2, e não de uma lista paralela: o que a listagem mostra é o que
  trava, por construção. O Bloco 1 se divide em 1.1 (consistência estrutural), 1.2 (célula
  pendente), 1.3 (singular e plural) e 1.4 (caixa, hífen, forma entre idiomas). O 1.1, o
  Bloco 2 e o nível geral travam toda a busca (`trava_global`); o 1.2 a 1.4 pulam só os termos
  da ocorrência (`termos_pulados`), e a busca corre para os demais (decisão do pesquisador,
  2026-12-07: gravar ao menos o que não depende da correção). Alternativa (travar tudo por
  qualquer ocorrência) deixava a busca inteira parada por uma proposta de caixa.
- **Recusa no registro, e não em arquivo novo.** `recusa_padronizacao` na tabela do termo
  segue a sincronia registro↔quadro: sai quando o termo sai, e não exige chave nova em
  `[dados]` (pasta fechada). Alternativa: arquivo `data/padronizacao.toml`, com chave de
  configuração e sincronia própria. A recusa de forma igual entre idiomas vale em qualquer das
  duas tabelas envolvidas.
- **Troca de número sem transferência de tabela.** A consulta foi da forma flexionada; a forma
  base entra aguardando consulta. A troca só de caixa mantém a tabela, porque a chave já é
  normalizada. Alternativa (transferir, como na adoção) daria à forma base uma evidência que
  não foi colhida para ela.
- **`termo_recomendado` na forma base:** a mesma função de forma base da padronização, sobre o
  rótulo, e a mesma de caixa baixa da adoção. Indecidível conserva o número do rótulo.
- **Controle sem o arquivo de flexões:** a padronização, o termo recomendado, a adoção e a
  consulta usam só as regras de flexão (`validacao._excecoes` devolve vazio, ponto único). O
  arquivo de flexões serve só à geração das expressões por base. O plural com exceção
  declarada é apontado, e o ReT o ignora ou recusa (decisão do pesquisador, 2026-12-07). A
  alternativa anterior (exceção invertida apontada) perdeu o objeto.
- **Forma base indecidível apontada:** com dois ou mais candidatos pela regra, o termo vai ao
  Bloco 1 com os candidatos e não é trocado por `termos padronizar`.
- **`aceite_ReT = ""`:** o TOML não tem nulo; o vazio é o "sem decisão" visível, como já é
  `termo_adotado = ""`. A ausência continua aceita na leitura.

## Risks / Trade-offs

- [Termo pulado fica aguardando consulta] → a listagem e a saída do `--gravar` o nomeiam; a
  consulta dele vem no `--gravar` seguinte à correção ou à recusa.
- [Troca de número reabre a consulta do termo] → uma requisição a mais por termo trocado.
- [Regravação muda a ordem dos campos de todas as tabelas] → diff grande e único no
  primeiro `--gravar`; sem perda de dado.
