# Tasks

## 1. Registro: layout novo, leitura do antigo e migração

- [x] 1.1 Em `src/rsl/termos/registro.py`, trocar a identificação para `faceta`, `idioma`,
  `termo_informado`; os campos do script para `consultado_em`, `recomendacao`,
  `termos_localizados` e `termo_recomendado`; os do pesquisador para `aceite_ReT` e
  `termo_adotado`. `aceite_ReT` passa a booleano, de domínio `true`/`false`, com ausência
  significando sem decisão. Atualizar `chave`, `chave_de`, `nome`, `colocado` e o cabeçalho do
  arquivo.
- [x] 1.2 Na leitura, aceitar o layout anterior e convertê-lo em memória: `termo` →
  `termo_informado`, `termos_recomendados` → `termos_localizados`, `parecer_ReT = ok/não` →
  `aceite_ReT = true/false`, valor vazio → ausente. Nome antigo e novo na mesma tabela,
  `aceite_ReT` não booleano e `termo_recomendado` no arquivo antigo MUST reprovar, nomeando a
  tabela e o campo. Preservar `consultado_em`, `recomendacao` e `termo_adotado`.
- [x] 1.3 Em `escreve`/`grava`, gravar no layout novo, com `termo_adotado` sempre e
  `aceite_ReT` só quando houver decisão. O primeiro `--gravar` regrava o
  `data/validacao_terminologica.toml` vigente sem perder campo. Conferir com uma cópia do
  arquivo atual: 151 tabelas entram e saem, e os campos do pesquisador ficam iguais.
- [x] 1.4 Ajustar os consumidores que leem os nomes antigos (`consulta.py`, `decisao.py`,
  `validacao.py`, `quadro.py` e `autoteste/validacao.py`) para os nomes novos, sem manter
  alias de compatibilidade no código.

## 2. `termo_recomendado` e adoção

- [x] 2.1 Calcular `termo_recomendado` em `registro.py` a partir de `termos_localizados`: com
  `recomendacao` preenchida, o primeiro item; sem recomendação, o mais próximo de
  `termo_informado` pela semelhança já existente (`semelhanca`); em `["sem sugestões"]`, o
  próprio `termo_informado`. Recalcular e regravar no `--gravar` de `termos validar` e de
  `termos buscar`.
- [x] 2.2 Preencher `aceite_ReT = true` automaticamente quando a lista for `["sem sugestões"]`
  e o aceite estiver ausente; não sobrescrever decisão já dada.
- [x] 2.3 Em `registro.adota`, trocar a condição de `parecer_ReT = ok` para
  `aceite_ReT = true`, adotar o `termo_recomendado` quando a forma diferir de
  `termo_informado` pela normalização, inclusive sem recomendação, e não sobrescrever
  `termo_adotado` preenchido. Manter a caixa baixa e a dispensa do plural. A listagem sem
  `--gravar` anuncia a adoção.
- [x] 2.4 Em `decisao.py`, trocar `parecer_ReT` por `aceite_ReT` na linha esperada: só
  `aceite_ReT = true` com `recomendacao` produz linha; `false` e ausente não produzem.

## 3. Duplicata no CT: detecção e remoção

- [x] 3.1 Em `src/rsl/coerencia.py`, detectar a mesma forma em mais de uma ocorrência do mesmo
  CT: comparação por `normaliza` dentro do mesmo idioma e por `grafia_entre_idiomas` (acento
  preservado) entre idiomas. Relatar CT, forma e células. Consumir por
  `problemas_classificacao`, de modo que `termos validar` e `documentos validar` usem a mesma
  regra.
- [x] 3.2 Em `src/rsl/termos/quadro.py`, calcular o sobrevivente pela precedência
  "Descritores correspondentes" > "Termos sinônimos ou relacionados" > "Termo livre" e, na
  mesma linha, o idioma nativo antes dos demais; empatado, a primeira ocorrência. Retirar as
  demais ocorrências do quadro e deixar a célula esvaziada sujeita à completude de idiomas.
- [x] 3.3 Em `sincroniza_sem_busca`, remover a duplicata mesmo com a etapa 1 reprovada por
  duplicata, revalidar e só bloquear a edição do protocolo pelas demais reprovações. Enquanto
  houver duplicata, `termos buscar --gravar` continua REPROVADO sem requisição.
- [x] 3.4 Expor a duplicata na listagem de `termos validar`: o que reprova, o que será
  retirado e o que sobrevive, antes de gravar.

## 4. `termos validar` com consulta e inclusão na célula pendente

- [x] 4.1 Em `cmd_validar`, receber `chamar` e consultar os instrumentos sempre que houver
  célula pendente de idioma; sem `--gravar`, só imprimir os candidatos. Não consultar termo já
  no quadro, termo congelado nem célula preenchida. Reaproveitar `sugestoes_dos_instrumentos`
  e `idiomas.coleta`; `termos sugerir` mantém a mesma consulta sem gravar.
- [x] 4.2 Com `--gravar`, incluir na célula o candidato mais próximo do idioma da célula que
  não recrie duplicata; sem candidato, deixar a célula pendente. Verificar a duplicata antes de
  gravar, com a mesma regra do bloco 3.
- [x] 4.3 Ajustar a trava da etapa 1: a duplicata bloqueia `termos buscar --gravar`, e
  `termos validar --gravar` pode removê-la; as demais reprovações do quadro continuam
  bloqueando a edição do protocolo. Atualizar as mensagens da listagem e de `termos buscar`
  para nomear a duplicata.

## 5. Gravação, STRs e interface

- [x] 5.1 Em `sincroniza_sem_busca`, com `--gravar`: gravar o TOML no layout novo, adotar,
  incluir o candidato da célula pendente, remover duplicatas, aplicar substituição e mudança de
  linha e regenerar as STRs divergentes. Sem `--gravar`, nada é gravado.
- [x] 5.2 Em `src/rsl/__main__.py`, atualizar a ajuda de `termos validar`: sem `--gravar` nada
  é gravado e a consulta fica restrita às células pendentes; com `--gravar`, inclui o
  candidato, remove duplicatas, adota, aplica ao quadro e regenera as STRs. Não pedir base.
- [x] 5.3 Atualizar `docs/protocolo_busca.md` e `README.md` onde citam `parecer_ReT`,
  `termo`, `termos_recomendados` e a regra de que `termos validar` não faz rede; atualizar a
  skill `estabelecer-controle-terminologico` com os nomes e as duas ações automáticas.

## 6. Autoteste

- [x] 6.1 Atualizar `src/rsl/autoteste/validacao.py` para os nomes novos e para
  `aceite_ReT` booleano; cada caso antigo de `parecer_ReT` vira caso de `aceite_ReT`.
- [x] 6.2 Acrescentar casos de migração: layout antigo lido, nome antigo e novo juntos
  reprovando, `aceite_ReT` textual reprovando, campos preservados na regravação e
  `termo_adotado` preenchido não sobrescrito.
- [x] 6.3 Acrescentar casos de `termo_recomendado`: grupo da recomendação, sem recomendação e
  sem sugestões; e de adoção com `aceite_ReT = true`, `false` e ausente, com e sem
  recomendação.
- [x] 6.4 Acrescentar casos de duplicata: mesma forma em dois idiomas removida com a
  precedência de linha antes de idioma, acento distinguindo a forma, remoção com a etapa 1
  reprovada só por duplicata e bloqueio de `termos buscar --gravar`.
- [x] 6.5 Acrescentar casos de rede no `validar`: consulta só de célula pendente, nenhuma
  requisição sem célula pendente, candidato incluído com `--gravar` e célula mantida pendente
  sem candidato seguro. Cada regra nova MUST ter um caso que falha quando ela é desligada.
- [x] 6.6 Rodar `python3 -m rsl autoteste executar` e conferir que os casos novos reprovam
  quando a regra é desligada, não só quando passam.

## 7. Fechamento

- [x] 7.1 Rodar `termos validar` sem `--gravar` no projeto real e conferir a listagem: migração
  pendente, duplicatas e candidatos das células pendentes, sem arquivo alterado.
- [x] 7.2 Rodar `termos validar --gravar`, depois `documentos validar` e `dados validar`;
  conferir o TOML no layout novo e o quadro sem duplicata.
- [x] 7.3 Rodar `python3 -m rsl autoteste executar` e `openspec validate
  controle-terminologico-duplicatas-e-layout --strict`.
