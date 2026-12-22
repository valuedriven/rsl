"""A base pela sigla: pasta, composição, derivado, procedimento e sondagens.

A interface do pacote é `da_base`: um interpretador e N arquivos de dados, com o
`adaptador.toml` de cada base como seam. Fora daqui ficam as operações que não são de uma
base — `gerar`, `iniciar`, `problemas_igualdade` e `le_exportacao` —, os `cmd_*` que o
`__main__` aponta e os ajudantes sem estado que os consumidores já usavam (leitura de bloco
e de relação, ordem e selo das sondagens, prosa, constantes dos leitores e da composição).
Nenhum módulo fora do pacote importa os seus submódulos; por isso esses nomes se leem daqui.
"""

from .. import achados
from ..erros import Reprovado
from .capacidades import capacidades_calculadas, mensagem_sem_lastro, sem_lastro
from .composicao import (Composicao, flexiona, grupo, grupo_de_dois, interior, literal,
                         vigentes)
from .derivado import MODO_CURADA, MODOS_EXECUCAO, base_derivada
from .inicio import cmd_iniciar, inicia
from .leitores import (CAMPOS, SEPARADOR_VALORES, TIPOS_RIS, le_arquivo, le_ris,
                       le_tabela, le_wos_txt, ris_de)
from .pasta import (divide_bloco, documento, le_bloco, le_fonte, le_relacao,
                    linhas_da_prosa, marcas_de_referencia, ordem_das_sondagens, pendentes,
                    relacao_verificada, resultado_admitido, resultados_vigentes, selo_de,
                    semente_no_texto, sementes_sem_texto, sementes_true, situacao_calculada,
                    transformacao_com_expressao)

# A forma da pasta da base e do resultado de sondagem: o que `sondagens`, `dados`, `busca`,
# a avaliação, os termos e o autoteste usam se lê aqui, não no submódulo.
from .esquema import (ARQUIVOS_DA_PASTA, ARQUIVOS_DO_FLUXO, ARQUIVOS_EDITAVEIS,
                      ARQUIVOS_OPCIONAIS, ARQUIVO_DA_TABELA,
                      ASPAS_TODO_TERMO, BLOCO_RESULTADOS_FIM, BLOCO_RESULTADOS_INICIO,
                      CATEGORIA_LEMATIZACAO, CATEGORIAS, CATEGORIAS_MINIMAS,
                      CONSULTA_MAIS_LONGA, C_DOI_MODELO, D_NEGACAO,
                      DERIVACAO_MORFOLOGIA, DERIVACAO_PADRAO, DERIVACAO_RADICAL,
                      DERIVACAO_SINGULAR, DESTINOS_COM_CLAUSULA, DESTINO_LOCAL,
                      DESTINO_TEXTO, ESQUELETO, ESTADOS_APLICAVEIS, ESTADO_DA_SITUACAO,
                      ESTADO_DOCUMENTADO, ESTADO_MEDIDO, ESTADO_NAO_VERIFICADO,
                      ESTATUTOS_COM_BLOCO, F, FORMA_ID_RES_SONDAGEM, F_CITACAO,
                      IDS_COM_SUFIXO_ACEITOS, I_EX, I_RET, I_SD, LEITURA_CALCULADA,
                      LEITURA_DECLARADA,
                      LINHA_EXECUCAO, LOCUCAO_REFERENCIA, MARCA_FORA_DO_PROTOCOLO,
                      METADE_PARTES, MOTIVO_PENDENTE, MOTIVO_RADICAL, NEGACAO,
                      NOMES_DA_PASTA, OPERADORES_NEGACAO, PENDENTE, PLURAL_EXPLICITO,
                      PLURAL_LEMATIZACAO,
                      PROSA_DO_ARQUIVO, PROSA_OBRIGATORIA, R, SECOES_DO_PROCEDIMENTO,
                      SITUACAO_MEDICAO, SITUACAO_NAO_VERIFICADO, TABELA_RESULTADOS,
                      TETO_NENHUM, TEXTO_FIXO, TRANSFORMACOES, T_PROSA, T_RES_SONDAGEM,
                      T_SONDAGENS, arquivo, arquivo_do_elemento, e_id_de_sondagem)

# A geração do procedimento importa `sincronia`, que importa `cobertura`, que importa este
# pacote: o nome é resolvido na primeira leitura, e não na importação, para não fechar o ciclo.
_DO_PROCEDIMENTO = ("cmd_gerar", "gera", "gera_base", "imprime_sondagem",
                    "problemas_igualdade", "selo_gravado", "sondagens_que_bloqueiam",
                    "variantes_previstas",
                    "_ensaio_derivacoes", "_ensaio_flexoes")


def __getattr__(nome):
    if nome in _DO_PROCEDIMENTO:
        from . import procedimento                                     # noqa: PLC0415
        return getattr(procedimento, nome)
    raise AttributeError(f"module {__name__!r} has no attribute {nome!r}")


# `le_exportacao`: o leitor escolhe pelo formato do arquivo, não pela base.
le_exportacao = le_arquivo


class Base:
    """A base `sigla`: a fonte da pasta, a composição e o derivado memoizado.

    A leitura é preguiçosa e na ordem fonte → composição → derivado: quem só lê a fonte não
    paga a composição, e a primeira leitura da composição ou do derivado aproveita o cálculo
    do outro. `composicao` reprova a flexão indecidível, como a geração do procedimento;
    `texto`, `roteiro` e `bloqueiam` leem o procedimento e as sondagens já compostos.

    Com `lastro` (o padrão), a composição vem do derivado memoizado pela chave de conteúdo, e
    a capacidade usada sem lastro reprova; sem ele, a composição é a corrente, sem memo, e as
    faltas ficam em `sem_lastro`, para o roteiro e o registro de uma base ainda bloqueada.
    """

    def __init__(self, ctx, d, sigla, flexao=True, lastro=True):
        self.ctx, self.d, self.sigla = ctx, d, sigla
        self.flexao, self.lastro = flexao, lastro
        self._fonte = self._comp = self._derivado = None

    @property
    def fonte(self):
        """A fonte lida e validada da pasta da base."""
        if self._fonte is None:
            self._fonte = (self._derivado or {}).get("fonte") or le_fonte(
                self.ctx, self.d, self.sigla)
        return self._fonte

    @property
    def comp(self):
        """A composição corrente, sem a conferência da flexão."""
        if self._comp is None:
            if self.lastro:
                derivado = self.derivado
                self._fonte, self._comp = derivado["fonte"], derivado["comp"]
            else:
                classe = getattr(self.ctx, "composicao", None) or Composicao
                self._comp = classe(self.ctx, self.d, self.fonte, flexao=self.flexao,
                                    lastro=False)
        return self._comp

    @property
    def derivado(self):
        """O derivado da base, memoizado pela chave de conteúdo do contexto."""
        if self._derivado is None:
            self._derivado = base_derivada(self.ctx, self.d, self.sigla, flexao=self.flexao)
        return self._derivado

    @property
    def composicao(self):
        """A composição, com a flexão indecidível reprovando nomeando a base."""
        comp = self.comp
        if comp.indecidiveis:
            raise Reprovado(
                f"{self.sigla}: flexão indecidível — " + "; ".join(
                    f"{e.termo!r} ({e.idioma}): {e.motivo}" for e in comp.indecidiveis)
                + f"; declarar a contagem em "
                  f"`{self.ctx.config.valor('protocolo.termos')}`",
                acao=achados.ORIENTACAO[achados.FLEXAO_INDECIDIVEL](
                    [self.sigla], self.ctx.config))
        return comp

    @property
    def forma_execucao(self):
        """A forma de execução declarada na fonte (`[execucao] forma`)."""
        return self.fonte["dado"]["execucao"]["forma"]

    @property
    def texto(self):
        """O procedimento de busca inteiro, como texto, nas sete seções da gramática; a
        flexão indecidível reprova, como na geração do procedimento."""
        from .procedimento import texto_procedimento                    # noqa: PLC0415
        return texto_procedimento(self.ctx, self.d, self.fonte, self.composicao)

    def roteiro(self, sd, com_resultado=False):
        """Linhas do roteiro completo da sondagem `sd`."""
        from .procedimento import roteiro_da_sondagem                   # noqa: PLC0415
        return roteiro_da_sondagem(self.fonte, self.comp, sd, com_resultado=com_resultado)

    def bloqueiam(self):
        """{id de sondagem: [capacidade]} das sondagens sem resultado que sustentam
        capacidade usada."""
        from .procedimento import sondagens_que_bloqueiam               # noqa: PLC0415
        return sondagens_que_bloqueiam(self.fonte, self.comp)


def da_base(ctx, d, sigla, flexao=True, lastro=True):
    """A base `sigla`: fonte, composição, derivado memoizado, roteiro e sondagens."""
    return Base(ctx, d, sigla, flexao=flexao, lastro=lastro)
