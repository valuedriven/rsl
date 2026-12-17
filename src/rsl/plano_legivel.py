"""Plano legível: o Markdown montado do modelo de `[gestao] modelo_plano` e dos arquivos de
`[gestao.plano]`.

`projeto gerar --plano` é a única via de escrita de `[relato] plano`. O documento é saída:
nenhum subcomando lê valor dele, e o ensaio reprova o que difere da geração a partir das
fontes correntes. As seções são as chaves de `[gestao.plano]`, derivadas de
`config.folhas("gestao.plano")`, e cada linha de marcador `${<chave>}` é substituída, sem
alteração, pelo texto do arquivo da chave; o título e a numeração já estão no arquivo.
"""

import re
from collections import namedtuple

from . import config as _config
from . import modelo as M
from . import saida_gerada as SG
from .config import rotulo as rotulo_de_chave

CHAVE = "relato.plano"
CHAVE_MODELO = "gestao.modelo_plano"
ROTULO_MODELO = rotulo_de_chave(CHAVE_MODELO)
CMD_GERAR = "python3 -m rsl projeto gerar --plano --gravar"
FONTE = "gestao.plano"

# Título de seção do documento montado (cabeçalho ATX), o mesmo de `modelo._TITULO`.
_TITULO = re.compile(r"^[ \t]{0,3}#{1,6}[ \t]+(?P<titulo>.+?)[ \t]*$", re.MULTILINE)
_Secao = namedtuple("_Secao", "id")


def chaves():
    """As chaves curtas das fontes de `[gestao.plano]`, na ordem do esquema."""
    return tuple(c.rsplit(".", 1)[1] for c in _config.folhas(FONTE))


def _secoes():
    """As seções declaradas para `modelo.monta`, derivadas de `[gestao.plano]`."""
    return tuple(_Secao(chave) for chave in chaves())


def _titulo_do_arquivo(chave, texto):
    """O primeiro título `#` de um arquivo de `[gestao.plano]`, sem marcadores Markdown e
    sem o escape `\\.`; reprova se o arquivo não tem título."""
    m = _TITULO.search(texto)
    if not m:
        raise M.ProtocoloInvalido(
            rotulo_de_chave(f"{FONTE}.{chave}"),
            f"arquivo de `[{FONTE}] {chave}` sem título `#`; a remissão ao plano usa o "
            "primeiro título do arquivo")
    return m.group("titulo").strip().replace("\\.", ".")


def remissoes(fontes):
    """Mapa `{chave: primeiro título do arquivo}` de todas as fontes de `[gestao.plano]`,
    derivado do texto de cada arquivo."""
    return {chave: _titulo_do_arquivo(chave, fontes[chave]) for chave in chaves()}


def _bloco_literal(texto):
    """O texto do arquivo como bloco do modelo, sem a quebra de linha final que
    `modelo.monta` já repõe entre as linhas do documento."""
    return texto[:-1] if texto.endswith("\n") else texto


def monta(fontes, modelo, *, conferir_falta=True, resolver=True):
    """O plano legível, a partir dos textos dos arquivos de `[gestao.plano]` (`{chave:
    texto}`) e do texto do modelo (`[gestao] modelo_plano`)."""
    if modelo is None:
        raise M.ProtocoloInvalido(
            ROTULO_MODELO, "modelo ausente; o plano legível precisa do arquivo de "
            "`[gestao] modelo_plano`")

    def render(secao):
        return _bloco_literal(fontes[secao.id])

    return M.monta(modelo, _secoes(), ROTULO_MODELO, render,
                   remissoes=remissoes(fontes), secao_remissao=FONTE,
                   conferir_falta=conferir_falta, resolver=resolver)


# ------------------------------------------------------------ conferência e geração
def problema_do_gerado(ctx, ligada=True):
    """Texto do problema se `[relato] plano` não é o que a geração produz (ou não existe);
    None se confere. `ligada=False` desliga a conferência, para o autoteste provar que o caso
    da edição à mão falha sem ela."""
    if not ligada:
        return None
    modelo = ctx.texto_modelo_plano
    if modelo is None:
        return ("`[gestao] modelo_plano` não existe; o modelo do plano legível é fonte — "
                f"criá-lo e gerar com `{CMD_GERAR}`")
    novo = monta(ctx.arquivos_do_plano, modelo)
    return SG.problema_do_defasado(
        ctx.texto_relato_plano, novo, chave=CHAVE, comando=CMD_GERAR, fonte=FONTE,
        assunto="o plano legível")


def _monta_do_contexto(ctx):
    """O plano legível do contexto; None se o modelo ausente impede a montagem na
    releitura (o modelo ausente na geração reprova ao levantar em `monta`)."""
    fontes = ctx.arquivos_do_plano
    modelo = ctx.texto_modelo_plano
    return None if modelo is None else monta(fontes, modelo)


def gera(ctx, gravar=False, saida=print):
    """Ensaio (diferença) ou gravação do plano legível. Devolve o código de saída."""
    fontes = ctx.arquivos_do_plano
    if ctx.texto_modelo_plano is None:
        monta(fontes, None)
    return SG.gera(
        ctx, gravar=gravar, saida=saida, chave=CHAVE, montador=_monta_do_contexto,
        comando=CMD_GERAR, fonte=FONTE, assunto="o plano legível",
        texto_atual=lambda: ctx.texto_relato_plano, releitura=releitura)


def releitura(ctx):
    """Contexto que relê do disco os arquivos de `[gestao.plano]` e o modelo (o autoteste
    injeta a mudança entre a leitura e a gravação por aqui). O modelo e as fontes injetados
    em memória no contexto não são trocados pelo arquivo configurado: são a cópia do
    autoteste."""
    def preserva(novo, antigo):
        if antigo.modelo_plano_em_memoria:
            novo = novo.com_modelo_plano(antigo.texto_modelo_plano)
        if antigo.fontes_do_plano_em_memoria:
            novo = novo.com_arquivos_do_plano(antigo.arquivos_do_plano)
        return novo
    return SG.releitura(ctx, preserva)


def cmd_gerar(ctx, a):
    return gera(ctx, gravar=a.gravar)
