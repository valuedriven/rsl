"""Forma do arquivo de avaliação: a rubrica e o grafo do projeto.

O arquivo é editado pelo pesquisador; nenhum subcomando o grava. A validação semântica é de
`avaliacao.rubrica`; aqui se declara só a forma.
"""

from ..dominio.esquema import AVALIACAO, CampoFonte, OPCIONAL, TabelaFonte
from .. import tabela_de_comandos as _T

# ================================================================ arquivo de avaliação
# A rubrica e o grafo do projeto, localizados por `[gestao] avaliacao`. O arquivo é
# editado pelo pesquisador; nenhum subcomando o grava. A validação semântica (componente
# existente, verificação registrada, aresta imposta, grafo acíclico) é de `avaliacao.rubrica`;
# a gramática descreve só a forma.
V = AVALIACAO
T_RAIZ_AVAL = TabelaFonte("avaliacao", V, "",
                          descricao="TOML inválido ou chave fora do esquema reprova o "
                                    "arquivo")
CampoFonte(T_RAIZ_AVAL, "versao", "texto",
           descricao="versão da rubrica; estampada no dossiê")

T_FAIXAS = TabelaFonte("avaliacao.faixas", V, "faixas",
                       descricao="faixas do índice, com os nomes fixos pelo esquema e os "
                                 "mínimos declarados na rubrica, em ordem decrescente")
CampoFonte(T_FAIXAS, "excelente", "numero", descricao="mínimo do índice para a faixa")
CampoFonte(T_FAIXAS, "bom", "numero", descricao="mínimo do índice para a faixa")
CampoFonte(T_FAIXAS, "parcial", "numero", descricao="mínimo do índice para a faixa")
CampoFonte(T_FAIXAS, "insuficiente", "numero", descricao="mínimo do índice para a faixa")

T_COMPONENTES = TabelaFonte("avaliacao.componentes", V, "componentes", multipla=True,
                            descricao="um componente por item; id repetido reprova")
CampoFonte(T_COMPONENTES, "id", "texto", descricao="FCTn, QTn, STRn, EBn ou id de código "
                                                   "ou artefato")
CampoFonte(T_COMPONENTES, "nome", "texto")
D_FONTE_COMPONENTE = CampoFonte(
    T_COMPONENTES, "fonte", "texto", dominio=("protocolo", "codigo", "artefato"),
    descricao="protocolo: existe no protocolo; codigo: exige `modulo` existente; artefato: "
              "exige `chave`")
CampoFonte(T_COMPONENTES, "ancora", "texto", OPCIONAL,
           descricao="âncora no documento de origem, quando houver")
CampoFonte(T_COMPONENTES, "modulo", "texto", OPCIONAL,
           descricao="módulo do código, relativo a `src/`; exigido com `fonte = \"codigo\"`")
CampoFonte(T_COMPONENTES, "chave", "texto", OPCIONAL,
           descricao="chave de caminho do `config.toml`, como `execucao.buscas`; exigida "
                     "com `fonte = \"artefato\"`; o caminho se escreve só no `config.toml`")
D_ESTADO_COMPONENTE = CampoFonte(
    T_COMPONENTES, "estado", "texto", OPCIONAL,
    dominio=("presenca", "procedimento", "execucao", "metricas"),
    descricao="como o estado do componente é apurado; padrão: presença do artefato")

T_ARESTAS = TabelaFonte("avaliacao.arestas", V, "arestas", multipla=True,
                        descricao="uma aresta por item; de/para citam componente declarado")
CampoFonte(T_ARESTAS, "de", "texto")
CampoFonte(T_ARESTAS, "para", "texto")
D_TIPO_ARESTA = CampoFonte(T_ARESTAS, "tipo", "texto",
                           dominio=("construcao", "conferencia", "manual"),
                           descricao="construcao: a saída é gerada da fonte e a verificação "
                                     "reprova a defasagem; conferencia: mede contra limiar; "
                                     "manual: não detectável automaticamente")
CampoFonte(T_ARESTAS, "verificacao", "texto",
           descricao="id do registro de verificações (construção e conferência) ou skill "
                     "que revisa a aresta manual")
D_ACAO_ARESTA = CampoFonte(T_ARESTAS, "acao", "texto",
                           dominio=("regenerar", "remedir", "revisar"))
# Conjunto fechado dos comandos de regeneração: os que a tabela marca `regenera` (gravam
# saída de geração só com `--gravar`, sem acesso à rede). `termos validar --gravar` fica fora:
# aplica ao quadro decisão do pesquisador, não regenera. Derivado da tabela, o nome não pode
# divergir dela.
COMANDOS_DE_REGENERACAO = _T.regeneracao()
C_COMANDO_ARESTA = CampoFonte(
    T_ARESTAS, "comando", "texto", OPCIONAL,
    descricao=f"só em aresta `construcao` com ação `regenerar`: o caminho do comando da "
              f"tabela que regenera o destino a partir da fonte, seguido das opções "
              f"declaradas desse comando (ex.: `projeto gerar --catalogo`), executado por "
              f"`projeto atualizar --gravar` com `--gravar`; o caminho base é um de "
              f"{{{', '.join(COMANDOS_DE_REGENERACAO)}}}. Caminho fora do conjunto, opção "
              f"não declarada para o comando, ou outra aresta, reprova o grafo com "
              f"PROTOCOLO_ILEGIVEL, nomeando a aresta e o comando; sem ele, a aresta se "
              f"regenera à mão")

T_SECOES = TabelaFonte("avaliacao.secoes", V, "secoes", multipla=True,
                       descricao="uma seção por item, na ordem da rubrica")
CampoFonte(T_SECOES, "id", "texto", descricao="id estável, usado por --secao")
CampoFonte(T_SECOES, "nome", "texto")
CampoFonte(T_SECOES, "peso", "numero", descricao="peso positivo; zero ou negativo reprova")
T_CRITERIOS_AVAL = TabelaFonte("avaliacao.secoes.criterios", V, "secoes.criterios",
                               multipla=True, pai=T_SECOES,
                               descricao="ao menos um critério por seção")
CampoFonte(T_CRITERIOS_AVAL, "id", "texto", descricao="id único no arquivo")
CampoFonte(T_CRITERIOS_AVAL, "nome", "texto")
CampoFonte(T_CRITERIOS_AVAL, "componente", "texto",
           descricao="componente declarado em [[componentes]]")
D_TIPO_CRITERIO = CampoFonte(T_CRITERIOS_AVAL, "tipo", "texto",
                             dominio=("check", "medida", "manual"),
                             descricao="check: verificação automática; medida: métrica; "
                                       "manual: pergunta ao revisor")
CampoFonte(T_CRITERIOS_AVAL, "verificacao", "texto",
           descricao="id do registro de verificações ou da métrica; manual cita a skill")
CampoFonte(T_CRITERIOS_AVAL, "peso", "numero", descricao="peso positivo")
CampoFonte(T_CRITERIOS_AVAL, "etapa", "texto", OPCIONAL,
           descricao="etapa a partir da qual o critério se aplica; antes dela, não aplicável")
