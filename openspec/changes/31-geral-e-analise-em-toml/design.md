# Design

## Contexto

Os oito arquivos do protocolo de busca já são TOML, com o esquema em `src/rsl/dominio/`:
cada entidade num módulo, `TabelaFonte`/`CampoFonte` declarando a forma, e `le_arquivo` e
`carrega` conferindo pelo esquema. `geral.md` e `analise.md` ficaram de fora dessa migração
(commit `70c885b`). Esta change os põe no mesmo regime, sem gerar nada deles: o documento
legível é da change 32.

## Decisões

1. **Dez chaves, uma regra.** `geral` e `analise` entram em `CHAVES_PROTOCOLO`
   (`dominio/esquema.py`) e em `CHAVES_DO_PROTOCOLO` (`config.py`), e `carrega` os confere
   como os demais. Não se cria um segundo caminho de leitura só para eles: arquivo fora do
   esquema reprova em qualquer subcomando que lê o protocolo, como já reprova um critério
   fora da forma. Alternativa descartada: conferi-los só em `protocolo validar`, que daria
   comportamento diferente por comando.

2. **Forma de `[protocolo] geral`** (arquivo `docs/protocolo/geral.toml`):
   - raiz: `titulo`, `vinculo_institucional`, `agencias_fomento`, `projeto_pesquisa`,
     `codigo_interno`, `equipe_executiva` (prosa, exigidos);
   - Etapa 1 — `[[obras_referencia]]`, `[[bibliotecas]]`, `[[estudos_iniciais]]`, cada item
     com `referencia` (ou `descricao`, nas bibliotecas), prosa;
   - Etapa 2 — `tematica`, `abordagem` (prosa, com os itens (a) e (b) na própria prosa),
     `objeto_estudo` e `[[recortes]]` com `nome` (temporal, espacial, domínio) e `descricao`.

   Os títulos ("Etapa 1 - Identificação de tópicos preliminares", "Etapa 2 - Delimitação do
   assunto", "Especificação da temática da revisão" etc.) vêm do RS Banyan e ficam como
   `exibicao` das declarações, sem renomear; o nível do título "Especificação da temática"
   passa a ficar sob a Etapa 2.

3. **Forma de `[protocolo] analise`** (arquivo `docs/protocolo/analise.toml`):
   - `[parametros]`: `cobertura_conceitual`, `granularidade`, `formalizacao` (prosa) e
     `[[parametros.niveis_formalizacao]]` com `id` (FOR1…FOR4), `nome` e `descricao`;
   - `avaliacao_validacao`, `limitacoes` (prosa) e `[[ausencias]]` (as três distinções);
   - `sintese`, `busca_retrospectiva`, `rastreabilidade` (prosa), `[[registros]]` (o que se
     preserva) e `[[versoes]]` (tratamento de versões do mesmo artefato).

   Nenhum campo vira parâmetro: a "uma geração" da busca retrospectiva continua na prosa.
   O nível de formalização ganha `Identificador` com prefixo `FOR` no documento
   `[protocolo] analise`, com numeração conferida.

4. **Identificadores sem colisão (decisão do pesquisador, 2026-12-16):** os níveis de
   formalização passam de F1…F4 a FOR1…FOR4, e as ferramentas de `[protocolo] instrumentos`,
   de F1…Fn a FER1…FERn (prefixo de `I_FERR`). A troca alcança o dado (`instrumentos` e as
   listas `ferramenta` de `procedimentos`), a prosa que cite os ids e o autoteste, que monta
   o id pelo prefixo declarado, sem literal. Nenhum id antigo é aceito nem recebe mensagem
   própria: o `F1` vira identificador fora da forma, como qualquer outro.

5. **Migração fiel.** O texto passa do Markdown ao TOML sem alteração de redação. As
   referências bibliográficas migram como estão (há formatos misturados, ABNT e APA): a
   correção é da skill `conferir-referencia`, fora desta change. O cabeçalho do modelo
   ("Revisão Sistemática Banyan | Versão Piloto – 2026 …") não é dado do projeto: sai do
   arquivo e entra no modelo do protocolo na change 32 (o texto fica no histórico do git).

## Riscos

- Perda de texto na conversão: conferida por script descartável (tarefa 1.3), que exige
  que todo parágrafo e item do Markdown apareça num campo do TOML.
