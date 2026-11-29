# Tasks

## 1. Arquivo da amostra em TOML

- [x] 1.1 Trocar `[analise] sensibilidade` para `sensibilidade_{base}.toml` e acrescentar `[saidas] leitura_sensibilidade` e `[saidas] perda` ao esquema e ao `config.toml`; verificar com `configuracao mostrar`
- [x] 1.2 Gravar `[[amostra]]` (só a amostra, campos na ordem `chave`, `elegivel`, `nota`, `titulo`, `ano`, `doi`), de forma atômica, com cabeçalho fixo que diz o que se edita; ler a classificação anterior do TOML e recusar `elegivel` fora de vazio, `sim` e `não` com DADOS; verificar com autoteste, incluindo o caso do valor fora do domínio falhando com a conferência desligada (demonstrar a falha)
- [x] 1.3 Guardar em `[[fora_da_amostra]]` a classificação de chave que deixou a amostra sem deixar a perda, e devolvê-la à amostra se a chave voltar; manter o relato da chave que saiu da perda; verificar com autoteste, cada caso falhando com a guarda ou o relato desligado
- [x] 1.4 Fazer `conferencia simular` ler o TOML; verificar com o autoteste da análise (casamento da amostra, recusa por amostra incompleta)

## 2. Ordem de leitura e saídas em temporários

- [x] 2.1 Calcular a semelhança TF-IDF (título, resumo, palavras-chave) de cada registro da amostra com as sementes da cópia de `[dados] zotero` e gravar a amostra em ordem decrescente, sem a medida no TOML; sem a cópia, ordem de título e relato nomeando `sementes copiar`; verificar com autoteste dos dois caminhos
- [x] 2.2 Provar no autoteste que trocar as sementes não muda o conjunto de chaves da amostra, com caso que falha se a seleção passar a usar a semelhança (demonstrar a falha)
- [x] 2.3 Gravar `tmp/leitura_sensibilidade_<base>.md` (título, ano, DOI, palavras-chave, resumo, semelhança, na ordem de leitura) e `tmp/perda_<base>.csv`; verificar com autoteste que o resumo não aparece no arquivo de `[analise]`
- [x] 2.4 Relatar a concordância (AUC e elegíveis por terço, com o tamanho e a declaração do que mede) só com a amostra inteira classificada; verificar com autoteste das amostras completa e incompleta

## 3. Migração e documentação

- [x] 3.1 Converter `analise/sensibilidade_scopus.csv` e `analise/sensibilidade_wos.csv` para TOML por script de uso único, rodar `conferencia sensibilidade` nas duas bases e conferir, chave a chave, que as classificações da Scopus continuam; registrar neste item o número de classificações antes e depois; `git rm` dos CSV
  - Scopus: 53 classificações antes e 53 depois (30 `sim`, 23 `não` em cada), nenhuma chave divergente ou faltante; WoS: 0 antes e 0 depois.
- [x] 3.2 Atualizar a skill `avaliar-resultados-da-busca` (classificar no TOML, ler a visão de leitura, ordem não é proposta) e o README (mapa de caminhos); verificar com `catalogo gerar` sem reprovação

## 4. Integração

- [x] 4.1 Rodar `projeto autoteste`, `dados conferir`, `conferencia sensibilidade` e `conferencia simular scopus` e registrar os códigos de saída e a concordância relatada da Scopus neste item
  - Códigos de saída: `projeto autoteste` 0 (991 casos, nenhuma falha); `dados conferir` 0; `conferencia sensibilidade` 0 (Scopus 30/53 = 56,6%; WoS 0/52); `conferencia simular scopus` 0.
  - Concordância relatada da Scopus: AUC 0,77; elegíveis por terço 14/17, 10/18, 6/18; amostra de 53.
- [x] 4.2 Aplicar os achados da verificação: exceção da sensibilidade em `Saídas preservadas`, cenário da amostra de uma só classe, teste da sonda não registrada e mensagem de migração com `.toml`; verificar com `projeto autoteste` e `openspec validate --strict`

## Workflow follow-up

- Implementar depois de `caminhos-e-nomes-dos-artefatos` arquivada.
- Sincronizar as specs e arquivar depois da verificação.
