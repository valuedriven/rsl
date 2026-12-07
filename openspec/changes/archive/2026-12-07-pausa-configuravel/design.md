# Design

## Context

O cliente TemaTres faz uma requisição por vez e para na primeira falha de fonte externa. A
pausa de 1,0 s é constante do cliente (`PAUSA`), decisão registrada na change arquivada
`2026-11-20-refatoracao-dos-scripts` (D8), com a razão de ser política de acesso ao serviço,
não parâmetro do projeto. A consulta sofre resets intermitentes no handshake TLS, e a única
forma de desacelerar sem editar código é parametrizar a pausa.

## Goals / Non-Goals

**Goals:**
- Dar ao pesquisador um valor persistente e validado para a pausa entre requisições ao
  TemaTres, sem introduzir nova tentativa.
- Manter o autoteste determinístico, com cliente injetado e pausa zero.

**Non-Goals:**
- Pausa dos clientes de metadados e do Zotero, que têm política própria.
- Pausa por instrumento, por endereço ou por operação.
- Opção de linha de comando e detecção automática de bloqueio.

## Decisions

**D1. A pausa passa a `[termos] pausa` no `config.toml`, obrigatória.**
A configuração já é o lugar dos parâmetros operacionais persistentes e o `configuracao
mostrar` os exibe. A alternativa — opção de linha de comando — não deixa o valor registrado
entre execuções; a alternativa — variável de ambiente — é reservada a `RSL_CONFIG` e à chave
do Zotero. A seção nova é `[termos]` porque a pausa pertence ao cliente do controle
terminológico, não à busca bibliográfica nem aos metadados.

**D2. A validação exige número finito não negativo; zero é válido.**
Zero é o valor que o autoteste já injeta e o que desliga a espera; negativos e `NaN`/`inf`
reprovam com CONFIGURACAO. O padrão de 1,0 s fica no `config.toml` e em `PAUSA`, para o
cliente construído sem configuração (autoteste).

**D3. O cliente injetado continua com pausa zero.**
A injeção de `chamar` existe para provar o comportamento sem rede e sem espera; a pausa da
configuração vale só no caminho real. Isso preserva o autoteste e não muda a regra de uma
requisição por vez.

## Risks / Trade-offs

- A pausa maior reduz a taxa, mas não elimina o reset de TLS; a interrupção e a retomada
  manual continuam sendo o comportamento esperado.
- A chave nova é obrigatória: um `config.toml` antigo reprova com CONFIGURACAO e a mensagem
  nomeia a chave, o que é preferível a um padrão latente que divirja do arquivo.
