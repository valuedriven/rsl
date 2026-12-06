# Tarefas

## 1. Seleção da execução mais recente

- [x] 1.1 Em `src/rsl/busca/registro.py`: função que recebe as consultas válidas e uma expressão e devolve (lidas, deixadas de fora) — por base, o grupo de maior instante; `data_hora` sem fuso recebe o fuso local; ilegível ou vazia é `DadosInvalidos` nomeando a execução; o motivo das deixadas é "anterior à execução mais recente". Não alterar `consultas_do_corpus` nem `selecao_do_corpus`, que `expressoes derivar`, `fidelidade medir` e a deduplicação usam.
- [x] 1.2 Relato das execuções lidas e deixadas de fora da recuperação com `execucao`, base, expressão e `data_hora` de cada uma, separado por executada e sonda; as execuções de conferência seguem listadas como deixadas de fora com o motivo de hoje.

## 2. Recuperação da sonda em `recuperacao medir`

- [x] 2.1 Em `src/rsl/busca/recuperacao.py`: registros únicos da executada e da sonda a partir da seleção de 1.1 (mesma coleta conferida, recorte local e deduplicação); `registros_unicos` mantém o contrato usado pelo autoteste (só a executada).
- [x] 2.2 Tabela das sementes com a situação na executada e na sonda; resumo com a razão da executada contra o limiar (decide a passagem, código de saída inalterado) e a da sonda rotulada informativa, sem APROVADA/REPROVADA; sem execução da sonda, "não medida". Ajustar a ajuda do subcomando em `src/rsl/__main__.py` ("lê só as execuções registradas da executada" deixa de ser verdade).

## 3. Autoteste

- [x] 3.1 Em `src/rsl/autoteste/busca.py`, com registro sintético: EB4 em duas datas (só a mais recente lida, a anterior deixada de fora com a data); EB5 em partes com a mesma data (todas lidas); datas com e sem fuso; data ilegível reprova com DADOS; semente só na EB5 não conta na executada e conta na sonda; código de saída igual com e sem a sonda. Cada caso novo falha quando a regra correspondente é desligada. Verificação: `python3 -m rsl autoteste executar` termina sem caso que falhou (OK, ou PARCIAL só pelos casos dependentes de dados que o projeto ainda não tem).

## 4. Documentação e execução real

- [x] 4.1 `docs/procedimentos.md` (linha 228 e linha "Recuperação das sementes" da tabela de indicadores: nova linha para a recuperação informativa da sonda) e skill `avaliar-busca` (o que `recuperacao medir` relata, e que a da sonda não decide). Se o catálogo dos comandos é gerado do guia, `python3 -m rsl catalogo gerar` sem divergência.
- [x] 4.2 Rodar `python3 -m rsl recuperacao medir` sobre o registro real e conferir no relato: WoS EB4 só EX16; WoS EB5 EX18–EX22; Scopus EX5 e EX6; ERIC EB4 EX1–EX3 e EX13, EB5 EX4–EX12; BRAPCI EX1 e EX2, cada uma com a data e hora.

## 5. Catálogo e bloco gerado

- [x] 5.1 Em `src/rsl/catalogo.py`, deixar de exigir e de validar a declaração `totalizando ...` no topo do guia; a contagem de 63 passos do modelo continua calculada dos passos lidos.
- [x] 5.2 Em `src/rsl/catalogo.py`, deixar skill, script, subpasso e `Apoio:` opcionais; `Apoio:`, quando declarado, continua conferido (tipo, razão e a proibição de acompanhar skill ou script).
- [x] 5.3 Em `src/rsl/autoteste/catalogo.py`, trocar o caso da contagem declarada e o de passo sem apoio pelos casos de aceitação, e cobrir os cenários de 63 passos do modelo + 1 de adaptação e de lacuna declarada; cada regra restante continua provada com a regra desligada. Verificação: `python3 -m rsl autoteste executar` termina sem caso que falhou (OK, ou PARCIAL só pelos casos dependentes de dados que o projeto ainda não tem).
- [x] 5.4 Regravar o bloco gerado com `python3 -m rsl catalogo gerar --gravar` e conferir que `python3 -m rsl catalogo gerar` termina com 0.
