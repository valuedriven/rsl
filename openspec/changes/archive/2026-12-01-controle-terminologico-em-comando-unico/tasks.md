# Tasks

## 1. Referência antes da migração

- [x] 1.1 Gravar em `tmp/` uma cópia de `data/consultas_terminologicas.json` e de `data/validacao_terminologica.toml` e a saída de `documentos conferir` com o código atual; verificar que os três arquivos de referência existem

## 2. Registro por termo

- [x] 2.1 Reescrever a leitura e a gravação do registro em `src/rsl/termos/registro.py`: `[[termos]]` com os campos do design D2, domínios de `recomendacao` e `parecer_ReT`, reprovação de campo desconhecido, chave repetida e `[[decisoes]]` (formato anterior); verificar com o autoteste de dados, cada reprovação com caso que falha quando a validação é desligada
- [x] 2.2 Implementar a sincronização com o quadro (design D3): registro em memória gerado das chaves do quadro, preservando os campos das chaves que permanecem; verificar com autoteste (termo acrescentado, termo retirado, mesma forma em dois idiomas, campos preservados) e demonstrar a falha com a sincronização desligada
- [x] 2.3 Fazer `documentos conferir` reprovar o registro em disco dessincronizado, nomeando termos ausentes e excedentes; verificar com autoteste sobre cópia em memória

## 3. Consulta, precedência e congelamento

- [x] 3.1 Implementar a consulta por termo com precedência e parada no primeiro descritor (design D4), reutilizando o cliente `tematres.py` sem mudar as regras de consulta; verificar com autoteste sobre respostas em memória (descritor no primeiro, descritor só no segundo, sinônimo sem descritor, nenhum descritor) e demonstrar a falha com a parada desligada
- [x] 3.2 Converter os desfechos da similaridade e da forma não informada em `encontrados`, sem recomendação; verificar com autoteste (item único, item único por não preferido, termo no meio do rótulo, vários itens, sem item, forma não informada) e demonstrar a falha quando a similaridade gera recomendação
- [x] 3.3 Implementar o congelamento (design D5): termo com `consultado_em` fora dos pendentes; termo interrompido sem `consultado_em` e sem resultados parciais; relato do congelado em instrumento que deixou de ser planejado; verificar com autoteste e demonstrar a falha com o congelamento desligado
- [x] 3.4 Implementar a pré-checagem do endereço (metadados do vocabulário) antes da primeira consulta a cada endereço, interrompendo com FONTE_EXTERNA; verificar com autoteste de fonte externa injetada (erro de rede, 429, recusa na pré-checagem), conferindo que nenhuma requisição seguinte é feita

## 4. Linha esperada pela recomendação e parecer

- [x] 4.1 Reescrever o cálculo da linha esperada em `src/rsl/termos/decisao.py` e `src/rsl/coerencia.py` sobre `recomendacao` e `parecer_ReT` (design D6), mantendo a parte estrita e a editorial; verificar com autoteste (`ok`+descritor, `ok`+sinônimo, `não`, parecer vazio, registro ausente, valor fora do domínio) e demonstrar a falha com `não` tratado como `ok`

## 5. Fases de padronização e de outros idiomas

- [x] 5.1 Implementar a fase de padronização (design D7) sobre o quadro, com `flexao.py` para número e sem relato quando indecidível; verificar com autoteste sobre quadro em memória (plural entre singulares, hífen divergente, caixa, número indecidível) e com `termos validar` no quadro real, conferindo que nada é gravado
- [x] 5.2 Adaptar a lógica de recomendação entre idiomas para a fase 3 (design D8), aplicada só aos termos consultados na execução com `--gravar`, impressa e não gravada; verificar com autoteste de respostas em memória que o registro e o protocolo ficam idênticos

## 6. Comando único e interface

- [x] 6.1 Implementar `termos validar [--gravar] [--listar]` (design D1 e D9): listagem sem rede por padrão, `--gravar` com consulta, gravação atômica a cada N termos e listagem ao fim, ações pendentes no quadro (mover de linha, `termo_ajustado`) e código de saída pela fase 1; verificar com autoteste que a listagem não faz requisição (cliente que reprova qualquer chamada) e que o `--gravar` não altera o protocolo
- [x] 6.2 Retirar `termos sondar`, `exportar`, `importar` e `recomendar` do parser e do código e incluí-los no autoteste de nomes antigos (saída USO); verificar com `python3 -m rsl termos -h` e `projeto autoteste`
- [x] 6.3 Retirar `[dados] consulta_terminologica` do esquema da configuração e incluí-la nas chaves retiradas, com a mensagem da spec; verificar com o autoteste de configuração sobre cópia com a chave

## 7. Migração dos dados

- [x] 7.1 Converter sem rede os resultados do JSON para o registro novo (Migration Plan, passo 2), com código descartável fora de `src/` e do repositório, pareceres descartados; registrar neste item quantos termos foram convertidos e quantos ficaram aguardando, calculados pela conversão
  - Resultado da conversão (calculado pelo script descartável, sobre `tmp/ref_controle_terminologico/consultas_terminologicas.json`, 56 linhas, e o quadro de 85 termos): 46 termos convertidos e congelados (15 `descritor`, 1 `sinônimo`, 30 sem recomendação) e 39 aguardando consulta, todos por falta de linha consultada em algum instrumento planejado (tbci 7, brased 17, unesco 15).
- [x] 7.2 Conferir o registro convertido: `documentos conferir` sem reprovação de forma nem de sincronia (listar as reprovações de linha esperada por parecer ausente, que são esperadas) e `projeto autoteste` OK
  - `documentos conferir`: saída 1 (REPROVADO), sem reprovação de forma nem de sincronia; as reprovações são só as de linha esperada por parecer ausente, uma por termo em "Descritores correspondentes": representação do conhecimento, organização do conhecimento, ontologias (CT1 pt); ontology (CT1 en); ontología (CT1 es); educação (CT2 pt); education (CT2 en); educación (CT2 es); métodos de ensino (CT3 pt); educational practices, teaching methods (CT3 en); método de enseñanza (CT3 es); fatores de rendimento escolar (CT4 pt); educational environment (CT4 en); ambiente educacional (CT4 es). `projeto autoteste`: saída 0, todos os casos com o resultado esperado, sobre a base sintética (design D11).
- [x] 7.3 Apagar `data/consultas_terminologicas.json` e a chave do `config.toml`, depois da 7.2; verificar com `dados conferir` sem reprovação de arquivo fora das chaves
  - Ordem ajustada: a chave saiu do `config.toml` junto com a 6.3, porque, retirada do esquema, ela impede qualquer subcomando de ler a configuração; o JSON ficou em `data/` até a 7.2 aprovar e foi apagado aqui. `dados conferir`: saída 0.
- [x] 7.4 Rever a PD41 em `data/pendencias.json` com o estado novo (termos aguardando consulta pelo registro, não pelo resultado técnico) e a ação sugerida `termos validar --gravar`; verificar com `projeto pendencias`

## 8. Documentação

- [x] 8.1 Reescrever o passo "Estabelecer o controle terminológico" em `docs/procedimentos.md`, a partir da versão corrente (com a alteração local do pesquisador), citando só `python3 -m rsl termos validar` e `termos validar --gravar` e a skill principal; regenerar o bloco do catálogo com `catalogo gerar`; verificar sem reprovação de comando órfão ou opção inexistente
- [x] 8.2 Reescrever a skill `estabelecer-controle-terminologico`: visão geral das seis fases, ordem listar → decidir (parecer, termo ajustado, edição do quadro) → gravar → listar, o registro por termo e o congelamento, mantendo as regras metodológicas (autoridade × uso, não alucinar ausência, autoridade não atravessa a língua) e retirando as seções sobre resultado técnico, evidência embutida, reabertura, sonda e recomendar; verificar que nenhum dos subcomandos retirados é citado
- [x] 8.3 Atualizar `README.md` e as skills `gerar-strings-de-busca` e `destacar-termos-da-questao`; verificar com `grep -rn "termos \(sondar\|exportar\|importar\|recomendar\)\|consultas_terminologicas"` fora de `openspec/changes/archive` sem ocorrência além desta change
  - Ocorrências que permanecem fora de `openspec/changes/archive` e desta change, e por quê: `data/historico.md` (entradas de decisões passadas, que não se reescrevem); `openspec/specs/` (specs principais, atualizadas pela sincronização no arquivamento); `src/rsl/autoteste/nomes_antigos.py`, `configuracao.py` e `dados.py` (dados de teste que provam a recusa dos nomes e da chave retirados). A PD41 foi revista na 7.4.
- [x] 8.4 Registrar a decisão arquitetural (registro único por termo, congelamento, evidência temporária até o parecer) em `data/historico.md` pela skill `registrar-decisao`, sem contagens nem resultado de consulta; verificar com `documentos conferir`

## 9. Integração

- [x] 9.1 Rodar `projeto autoteste`, `documentos conferir`, `dados conferir`, `catalogo gerar` e `termos validar` no projeto real; registrar neste item o código de saída de cada um e as reprovações remanescentes, que devem ser só as de linha esperada por parecer ausente
  - Códigos de saída, depois de apagar o JSON: `projeto autoteste` 0 (todos os casos com o resultado esperado); `documentos conferir` 1; `dados conferir` 0; `catalogo gerar` 0; `termos validar` 1, sem requisição e sem gravar (hash do registro e do protocolo inalterados), com saída idêntica à de `--listar`. As reprovações remanescentes de `documentos conferir` e da fase 1 de `termos validar` são só as de linha esperada por parecer ausente, as mesmas listadas na 7.2.
  - Verificação (2026-11-30): depois da revisão D6 (cobrança estrita só com a validação completa), `documentos conferir` passou a sair com 0, e as divergências da linha "Descritores correspondentes" são relatadas, não reprovadas, enquanto houver termo sem parecer. O mesmo vale para a saída 1 registrada na 7.2.
- [x] 9.2 Com autorização do pesquisador, rodar `termos validar --gravar` para os termos aguardando consulta; se o serviço recusar, parar com FONTE_EXTERNA, sem nova tentativa, e manter a PD41 aberta
  - Executado uma vez, com autorização do pesquisador (2026-11-30). Fases 4 e 5 concluídas: os termos aguardando consulta foram consultados e o registro foi gravado, sincronizado com o quadro, sem alterar o protocolo (hash conferido). A fase 3 (outros idiomas) parou com FONTE_EXTERNA (erro de rede, `ConnectionResetError`, na ERIC), sem nova tentativa; os candidatos não são gravados. A busca dos termos não foi recusada.
  - Verificação (2026-11-30): a PD41 foi encerrada por decisão do pesquisador, com todos os termos do quadro consultados, e saiu de `data/pendencias.json`. Os candidatos de outros idiomas que a fase 3 não gerou ficaram registrados como PD43.

## 10. Listagem enxuta e edição do quadro (revisão de 2026-12-01)

- [x] 10.1 Reescrever a listagem para mostrar só as pendências, com o primeiro dos termos recomendados e a contagem dos demais, e mover o limite da mudança de `Caminho` para a ajuda; verificar com autoteste que o termo sem pendência não aparece
- [x] 10.2 Implementar o plano das ações sobre o quadro (`termos/quadro.py`, design D12): substituição com transferência da tabela, movimento para a linha esperada, ações a decidir à mão; verificar com autoteste (substituição aplicada e transferida, termo adotado já no quadro, parecer `não` em Descritores)
- [x] 10.3 Gravar o protocolo no `--gravar` com releitura do quadro, atribuição única, regeneração das STRs e recusa do arquivo mudado durante a execução; verificar com autoteste sobre cópia temporária do protocolo (sem ação: idêntico; arquivo mudado: não gravado; releitura desligada: o caso falharia) e com ensaio sobre cópias do protocolo e do registro reais
- [x] 10.4 Atualizar spec, proposal, design, ajuda, skill, `docs/procedimentos.md` e `data/historico.md`

## Workflow follow-up

- O pesquisador preenche `parecer_ReT` e, quando quiser outra forma, `termo_adotado` (o campo `termo_ajustado` foi renomeado; `encontrados`, citado na 3.2, deu lugar a `termos_recomendados`), e decide à mão as ações que o `--gravar` não aplica (listadas como "a decidir à mão").
- PD43: candidatos de outros idiomas a obter por reconsulta, quando o pesquisador decidir.
- Arquivar a change depois da verificação e sincronizar as specs.
