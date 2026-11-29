# Spec Delta

## MODIFIED Requirements

### Requirement: Retorno declarado obrigatório no registro de execução
`busca registrar` SHALL exigir `--retorno` na validação de argumentos. Sem ele, o
subcomando MUST sair com USO antes de ler qualquer arquivo, e nada é registrado. A ajuda
(`-h`) SHALL apresentar `--retorno` como obrigatório.

#### Scenario: Sem retorno
- **WHEN** `busca registrar wos EB4 exportacao.txt` é executado sem `--retorno`
- **THEN** o subcomando sai com USO, nomeia `--retorno` como argumento exigido, e o
  registro das execuções não muda

#### Scenario: Ajuda
- **WHEN** `busca registrar -h` é executado
- **THEN** a sinopse mostra `--retorno RETORNO` fora de colchetes

#### Scenario: Retorno no arquivo novo
- **WHEN** `busca registrar` conclui uma execução com `--retorno 49`
- **THEN** a entrada em `data/consulta_bases.json` traz `retorno` igual a 49

### Requirement: Registro de execução ausente remete à primeira execução registrada
Quando `[dados] registro` não existe, `projeto pendencias` SHALL relatar a ausência e orientar o
registro da primeira execução com `busca registrar`. A orientação MUST NOT mandar
reconstituir o registro a partir dos procedimentos de busca ou da memória.

#### Scenario: Registro ausente
- **WHEN** `projeto pendencias` é executado sem `data/consulta_bases.json`
- **THEN** a linha da ausência nomeia `busca registrar` e não contém "reconstitua"
