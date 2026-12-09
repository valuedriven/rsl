# Design

## Contexto

Situação verificada no repositório em 2026-12-08:

- **Agrupamento técnico.** Os artefatos estão em `docs/`, `data/`, `analise/` e `buscas/`,
  localizados pelas seções `[documentos]`, `[documentos.protocolo]`, `[dados]` e `[analise]`
  do `config.toml`. `[dados] pasta` é fechada, com `historico.md` e `pendencias.json` como
  `reservados`, sem chave própria.
- **O código já resolve quase tudo pela configuração.** Restam caminhos montados ou
  presumidos em `achados.py` (pasta da base), `avaliacao/comandos.py` (padrão das pendências),
  `avaliacao/estado.py` (pendências pelo nome do arquivo) e nas mensagens de `config.py`.
- **Caminho literal fora do código.** Os caminhos configurados aparecem nas skills, no README,
  nos documentos do protocolo e do plano, nos procedimentos gerados, nos componentes de
  artefato do `avaliacao.toml` (`caminho = …`) e em requisitos de várias specs principais,
  além das chaves antigas citadas por nome.
- **Change absorvida.** `gestao-unificada-dos-termos` (0 de 16 tarefas) cria o arquivo de
  termos e o registro de consultas. O pesquisador decidiu absorvê-la aqui.

## Objetivos

- Artefatos agrupados por entidade: protocolo, gestão e execução.
- O caminho de cada artefato escrito num só lugar, o `config.toml`; todos os demais citam a
  chave.
- Gestão dos termos implantada já nos lugares definitivos.

Fora dos objetivos: decompor o protocolo em TOMLs por entidade, `registro_coleta.md`,
`mapeamento_zotero.toml`, `snapshots_prisma.toml`, `snowballing/`, `extracao/`, e reorganizar
`src/rsl`. Ficam para changes próprias.

## Mapeamento

| Atual | Chave nova | Caminho novo |
| --- | --- | --- |
| protocolo de busca | `[protocolo] busca` | `protocolo/busca.md` |
| protocolo de análise | `[protocolo] analise` | `protocolo/analise.md` |
| informações gerais | `[protocolo] geral` | `protocolo/geral.md` |
| guia de procedimentos | `[protocolo] guia` | `protocolo/guia_execucao.md` |
| conjunto-semente | `[protocolo] sementes` | `protocolo/conjunto_semente.toml` |
| glossário (sem chave hoje) | `[protocolo] glossario` | `protocolo/glossario.toml` |
| (novo) arquivo de termos | `[protocolo] termos` | `protocolo/controle_terminologico.toml` |
| plano, por seção de 1º nível | `[gestao.plano] introducao`, `escopo`, `cronograma`, `recursos`, `custos`, `qualidade`, `riscos`, `uso_ia` | `gestao/<chave>.md` |
| histórico de decisões | `[gestao] decisoes` | `gestao/decisoes_metodologicas.md` |
| pendências | `[gestao] pendencias` | `gestao/pendencias.json` |
| avaliação (rubrica e grafo) | `[gestao] avaliacao` | `gestao/avaliacao.toml` |
| pasta de cada base | `[execucao] buscas` | `execucao/buscas/{sigla}` |
| registro das execuções | `[execucao] registro` | `execucao/auditoria_corpus/registro_execucoes.json` |
| (novo) registro de consultas terminológicas | `[execucao] consultas` | `execucao/consultas_terminologicas.toml` |
| sensibilidade por base | `[execucao] sensibilidade` | `execucao/analises/sensibilidade_{base}.toml` |
| validação terminológica e exceções de flexão | — | migradas por `termos migrar` e retiradas |
| `[dados] temporarios`, `execucoes`, `zotero`, `metadados`, `restauracao` | `[temporarios] pasta` e homônimas | inalterados |

`[saidas]`, `[zotero]`, `[metadados]`, `[padroes]`, `[conferencia]`, `[busca]` e `[termos]`
não mudam. `docs/` fica reservada às saídas finais e sai vazia desta change. `.agents/skills/`
fica onde está, por convenção da ferramenta.

## Decisões

1. **Seção por entidade com `pasta`.** Cada seção versionada declara `pasta`, e o leitor da
   configuração exige que toda chave da seção fique dentro dela. O lugar de um arquivo novo
   fica decidido pela seção em que a chave entra, sem conferência posterior.
2. **Pasta fechada por entidade.** A regra da antiga `[dados] pasta` passa às três pastas,
   com os padrões `{sigla}` e `{base}` expandidos. `reservados` desaparece: histórico e
   pendências ganham chave.
3. **Caminho só na configuração.** O código obtém caminho só pela configuração. Para o texto,
   `documentos validar` deriva da configuração os caminhos resolvidos e reprova o arquivo
   versionado que os contenha (exceto `config.toml`, `.gitignore` e as changes do OpenSpec, que
   planejam a mudança de lugar e por isso citam caminhos). Por
   derivar da configuração, a conferência cobre a chave nova sem edição. A citação é a chave
   entre crases (`` `[protocolo] guia` ``), com o nome do documento quando ajuda a leitura.
   Nomes fixos de arquivo dentro da pasta da base (`adaptador.toml` etc.) são gramática, não
   caminho configurado, e continuam citáveis.
4. **Componente de artefato por chave.** O `avaliacao.toml` troca `caminho` por `chave`; o
   procedimento por base usa `chave = "execucao.buscas"` com o nome do arquivo da pasta da
   base declarado pela gramática.
5. **Plano por seção.** Cada seção de primeiro nível vira um arquivo, com título e numeração
   inalterados (são do RS Banyan). Quem trata o plano (etapa M1, relatório, panorama) percorre
   `[gestao.plano]`.
6. **Movimentação com `git mv`**, para preservar o histórico de cada arquivo. O plano se
   dividiria num commit separado do movimento; na execução, a divisão foi no mesmo commit
   (`e369be7`), e os arquivos de `[gestao.plano]` não herdam o histórico do plano anterior,
   que fica no git sob o caminho antigo.
7. **Entradas antigas do registro de decisões não se reescrevem.** Citam caminhos que já não
   são valores da configuração e por isso não reprovam; são registro do passado.
8. **Deltas das demais specs por transformação mecânica.** Os requisitos que citam caminho
   literal, e os que citam chave antiga pelo nome, recebem bloco MODIFIED gerado por script a
   partir da tabela acima (`scripts/gera.py`, que os seleciona, e `scripts/ajustes.py`, com a
   redação dos casos sem correspondência única), conferido por `openspec validate` e por
   leitura do diff. O cenário não muda de nome nem de número.

### Decisões herdadas de `gestao-unificada-dos-termos`

Valem sem alteração, salvo a 5:

1. Leitura combinada por `(faceta, idioma, termo)` do registro de consultas e do arquivo de
   termos; os chamadores leem os mesmos campos.
2. Escrita textual: só os blocos afetados se reescrevem, preservando comentários e ordem;
   cada arquivo é relido e conferido antes da troca.
3. Gravação dos dois arquivos tudo ou nada: dois temporários, cópia de segurança do primeiro,
   restauração se a segunda troca falhar.
4. Palavra principal: em `en`, a última palavra (último segmento com hífen); em `pt` e `es`,
   a primeira. Precedência termo → palavra → regra.
5. **Retificada:** `termos migrar` roda já com a configuração por entidade e lê as origens só
   pelos argumentos; deixa de existir a configuração de transição com as chaves anteriores.
   Não condensa exceções em palavras: lista as candidatas.
6. `[[formas_da_base]]` no `adaptador.toml`, escrita sem flexão.

## Riscos e compromissos

- **Mudança em bloco.** Toda chave de caminho muda de nome. Mitigação: as chaves antigas
  reprovam nomeando a nova, e `configuracao mostrar` exibe o mapa resolvido.
- **Conferência de caminho literal é conferência, não construção.** Impede o defeito no texto
  só depois de escrito; por derivar da configuração, não defasa. Prova-se que reprova.
- **Deltas mecânicos em muitas specs.** Volume grande de MODIFIED; o risco é omitir cenário. O
  validador do OpenSpec recusa a omissão.
- **Duas fontes para o mesmo termo** (herdado): o quadro e o arquivo de termos precisam
  bater; a dessincronia reprova.
- **Memórias e documentação externa ao repositório** citam caminhos antigos; atualizar depois
  do apply.

## Plano de migração

1. Retirar a change `gestao-unificada-dos-termos` (o git a guarda).
2. Implantar o esquema novo da configuração e o código.
3. `git mv` dos arquivos; reescrever o `config.toml` por entidade; dividir o plano.
4. `termos migrar` em ensaio com as origens antigas; o pesquisador roda com `--gravar` e
   retira os dois arquivos anteriores.
5. `termos validar --gravar`, `base gerar` (ensaio), declaração das palavras candidatas pelo
   pesquisador, `base gerar --gravar`, `catalogo gerar`.
6. `dados validar`, `documentos validar` e `autoteste executar` sem reprovação.
