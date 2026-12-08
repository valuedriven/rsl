# Tarefas

## 1. Versão ativa no registro

- [ ] 1.1 Cálculo central da versão ativa por `(base, expressao)`: grupo de maior `data_hora`,
      empate incluído, `expurgada` fora da disputa, status inválido sem reativação da execução
      anterior, retorno zero concorrendo
- [ ] 1.2 Todos os leitores de análise passam a usar a versão calculada: consultas do registro,
      indicadores, sensibilidade, fidelidade, anatomia, simulação, deduplicação, derivação,
      complemento e `execucoes obter`; a leitura recusa execução `expurgada`
- [ ] 1.3 `dados validar`: `estado` obrigatório e restrito a `ativa`/`vencido`/`expurgada`;
      coerência entre estado gravado e cálculo; expurgada não mais recente que a ativa

## 2. Estado materializado e comandos

- [ ] 2.1 `execucoes importar`: gravar `estado` `ativa` na execução nova e recalcular o par
- [ ] 2.2 `execucoes versoes [BASE] [EXPRESSAO] [--gravar]`: plano por par, gravação do estado e
      códigos de saída
- [ ] 2.3 Migração do registro atual: plano revisado antes de `--gravar`, preenchimento das 23
      entradas sem estado, leitura de `nao executado` como `vencido` se aparecer

## 3. Zotero

- [ ] 3.1 `zotero.py`: mover coleção (troca de coleção-mãe) e apagar coleção e itens, com
      `If-Unmodified-Since-Version`, um pedido por vez, sem nova tentativa
- [ ] 3.2 Movimentação da coleção vencida para `obsoletas` em `execucoes importar` e em
      `execucoes versoes --gravar`: criação de `obsoletas`, idempotência e devolução da ativa
      movida por engano
- [ ] 3.3 `execucoes expurgar [BASE] [EXPRESSAO] [--gravar]`: plano, regra de segurança dos
      itens, lotes de até 50, ordem itens→coleções, estado `expurgada`, relato de item na
      lixeira
- [ ] 3.4 Ensaio do expurgo numa coleção descartável, com um item, pela via configurada, antes do
      primeiro expurgo real

## 4. Panorama

- [ ] 4.1 `projeto mostrar` em todas as views conta e lista só as ativas

## 5. Autoteste e documentação

- [ ] 5.1 Casos dos requisitos desta change, cada conferência nova com o caso que falha quando ela
      é desligada; casos sintéticos de empate, status inválido, expurgo com item compartilhado,
      item em `duplicatas` e item em sementes
- [ ] 5.2 `README.md` e `docs/procedimentos.md`: os dois comandos novos, a regra da versão ativa e
      a ordem da migração
- [ ] 5.3 `data/historico.md`: decisão e data
- [ ] 5.4 `autoteste executar`; migração ensaiada sobre cópia do registro real, com o plano
      conferido antes de o pesquisador gravar
