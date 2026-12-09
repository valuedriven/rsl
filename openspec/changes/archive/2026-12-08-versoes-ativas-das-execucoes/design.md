# Desenho

## Contexto

O registro tem 43 execuções em 2026-12-08: 20 marcadas `vencido` e 23 sem `estado`. Já existe
um cálculo de execuções mais recentes por base e expressão, usado só pela recuperação das
sementes, e um filtro de estado excluído usado por quase todos os leitores. O acesso ao Zotero
cria coleção e importa itens; não move e não apaga.

## Decisões

1. **Chave da versão**: `(BDn, expressao)`.
2. **Versão ativa**: o grupo de execuções do par com o maior `data_hora`, empatadas incluídas.
   O grupo é exigido pelos dados: BD1/EB5 tem 6 execuções no mesmo instante, BD3/EB4 tem 4 e
   BD3/EB5 tem 9.
3. **Derivado é autoritativo, materializado é conferido**: os leitores calculam a versão ativa
   do registro e não obedecem ao campo `estado`; `dados validar` reprova divergência. Uma
   marcação esquecida não contamina a análise, e a marcação continua visível e expurgável.
4. **Sem reativação**: se o maior `data_hora` do par tem status inválido, o par fica sem versão
   ativa e a leitura reprova; não se volta à execução anterior.
5. **Retorno zero participa**: a rodada mais recente vence mesmo sem coleção no Zotero.
6. **`estado`**: `ativa`, `vencido`, `expurgada`; `vencido` é mantido como nome da versão
   anterior. `nao executado`, ausente dos dados e do contrato, é lido como `vencido` durante a
   transição.
7. **Marca no Zotero**: a coleção vencida é movida para a subcoleção `obsoletas` da coleção das
   buscas, ao lado de `duplicatas`; o nome não muda.
8. **Expurgo**: apaga itens e coleção, preservando o item compartilhado. O cache e o
   `identificador` ficam; o estado passa a `expurgada`.
9. **Panorama**: conta e lista só as ativas.
10. **Instante**: `data_hora` sem fuso é lida como hora local, como nas demais leituras do
    projeto; a comparação é sempre dentro do mesmo par base e expressão.

## Fluxo

```text
execucoes importar
  -> registra a execução como ativa
  -> recalcula o par: ativa / vencido
  -> move as coleções vencidas para obsoletas

leitores de análise
  -> calculam a versão ativa do registro
  -> ignoram vencidas e expurgadas

projeto mostrar
  -> conta só as ativas

execucoes versoes [--gravar]
  -> plano por par: ativas, vencidas, expurgadas, divergências
  -> grava estado, move coleções, devolve à base a ativa movida por engano

execucoes expurgar [--gravar]
  -> plano: coleções vencidas, itens a apagar, itens mantidos e motivo
  -> apaga itens exclusivos em lotes de até 50
  -> apaga as coleções, uma a uma
  -> estado = expurgada
```

## Regra de segurança do expurgo

```text
item de coleção vencida
  |
  +-- todas as coleções do item estão no conjunto expurgado,
  |   o item não está em `duplicatas` de execução preservada
  |   e não está na coleção de sementes?
  |        -> apaga o item
  |
  +-- caso contrário
           -> mantém o item; apaga só a coleção; relata o motivo
```

A regra protege o item que também está na coleção ativa, o item de `duplicatas` de que a
reobtenção depende, o item das sementes e o item de coleção fora do filtro do expurgo.

## Migração

`execucoes versoes --gravar` é a migração única; sem `--gravar`, mostra o plano. Sobre o
registro de 2026-12-08, o cálculo resulta em **28 ativas e 15 vencidas**. Cinco execuções hoje
`vencido` passam a ativa: BD1/EX1 (EB2) e BD2/EX2 (EB2), únicas da sua expressão; BD1/EX2 (EB3)
e BD2/EX3 (EB3), também únicas; e BD1/EX17 (EB5), empatada com o grupo ativo.

## Incerteza verificada

A documentação oficial descreve `DELETE /items/<chave>` como exclusão do item e não distingue
lixeira de exclusão permanente; a distinção apareceu em fonte secundária. O comando confere
depois de excluir e relata item que foi para a lixeira, sem esvaziar a lixeira.
