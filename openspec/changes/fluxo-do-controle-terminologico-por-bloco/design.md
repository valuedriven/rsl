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

- **Trava = Blocos 1 e 2 da listagem.** O bloqueio passa a ser calculado das mesmas
  ocorrências que a `Arvore` põe nas fases 1 e 2, e não de uma lista paralela. Garante por
  construção que o que a listagem mostra é o que trava. Alternativa (ampliar `etapa1` à mão)
  recriaria a divergência que motivou o pedido.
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
- **Exceção invertida:** detectada quando a forma declarada gera, pela regra, o termo da
  exceção como plural; a proposta é suprimida e a ocorrência vai ao Bloco 1.
- **`aceite_ReT = ""`:** o TOML não tem nulo; o vazio é o "sem decisão" visível, como já é
  `termo_adotado = ""`. A ausência continua aceita na leitura.

## Risks / Trade-offs

- [O registro atual tem 8 termos sem aceite e o quadro, duas exceções `en` no padrão
  invertido com as duas formas no CT3] → depois do apply, o `termos buscar --gravar` fica
  travado até o ReT decidir; é o comportamento pedido.
- [Troca de número reabre a consulta do termo] → uma requisição a mais por termo trocado.
- [Regravação muda a ordem dos campos de todas as tabelas] → diff grande e único no
  primeiro `--gravar`; sem perda de dado.
