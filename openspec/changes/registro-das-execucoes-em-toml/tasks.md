## 1. Registro em TOML

- [ ] 1.1 Leitor e escritor TOML do registro (string literal multilinha para `texto`, troca
      só da entrada afetada); `execucoes importar` e os leitores de análise sobre o TOML;
      casos de aspas e de `'''` no autoteste
- [ ] 1.2 Recusa do registro em JSON na configuração (design, decisão 3), com os dois casos de
      autoteste, cada um falhando com a recusa desligada
- [ ] 1.3 `scripts/migra_registro.py` (na change): converte o JSON e confere a igualdade das
      estruturas lidas

## 2. Specs

- [ ] 2.1 Deltas MODIFIED para os requisitos de outras specs que citam o registro em JSON;
      `openspec validate registro-das-execucoes-em-toml` e leitura do diff

## 3. Movimentação no projeto

- [ ] 3.1 Conversão do registro para `registro_coleta.toml` e `[execucao] registro` apontando
      para ele; skills, README e guia citando o formato novo
- [ ] 3.2 `autoteste executar`, `dados validar` e `documentos validar` sem reprovação
