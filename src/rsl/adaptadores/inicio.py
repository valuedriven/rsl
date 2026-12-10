"""`base iniciar`: a pasta de uma base nova, com os três arquivos editáveis."""

import os
import pathlib

from .. import gramatica as G
from ..config import RAIZ
from ..erros import Uso
from ..saida import Saida

def _toml_texto(v):
    return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'


def textos_inicio(d, sigla):
    """{papel: texto} dos três arquivos editáveis da pasta de uma base nova, pelos modelos
    da gramática: o derivável do protocolo, do quadro e do arquivo de sementes preenchido, o
    resto com a marca PENDENTE."""
    b = next(x for x in d["bases"] if x["sigla"] == sigla)
    P = _toml_texto(G.PENDENTE)
    sintaxe = "\n".join(
        f"[[sintaxe]]\nelemento = {_toml_texto(c)}\ncategoria = {_toml_texto(c)}\n"
        f"sondagem = {P}\n" for c in G.CATEGORIAS)
    capacidades = "\n".join(f"[adaptador.{c}]\nelemento = {P}\n"
                            for c in G.CAPACIDADES)
    criterios = []
    for c in d["criterios"]:
        criterios.append(f"[[criterios]]\nids = [{_toml_texto(c['id'])}]\n"
                         f"rotulo = {_toml_texto(c['dimensao'] + ' — ' + c['acao'])}\n"
                         f"destino = {P}\ncomo = {P}\n")
    idiomas = "\n".join(f"{f['id']} = [{', '.join(_toml_texto(i) for i in d['idiomas'])}]"
                        for f in d["facetas"])
    composicao = "\n".join(f"[[composicao.facetas]]\nfaceta = {_toml_texto(f['id'])}\n"
                           f"campo = {P}\nforma = {P}\n" for f in d["facetas"])
    expressoes = "\n".join(f"[[execucao.expressoes]]\nid = {_toml_texto(e)}\ntitulo = {P}\n"
                           for e in sorted(d["expressoes"], key=lambda x: int(x[2:])))
    sementes = "\n".join(f"[[sementes]]\ndoi = {_toml_texto(s['doi'])}\nobservacao = \"—\"\n"
                         for s in d["sementes"] if sigla in s["bases"])
    comum = {"nome": b["nome"], "bd": b["id"], "sigla": sigla, "pendente": G.PENDENTE}
    return {papel: G.MODELOS_INICIO[papel].format(
        natureza=G.NATUREZA_INICIO[papel], arquivo=G.arquivo(papel), sintaxe=sintaxe,
        capacidades=capacidades, criterios="\n".join(criterios), idiomas=idiomas,
        composicao=composicao, expressoes=expressoes, sementes=sementes, **comum)
        for papel in G.ARQUIVOS_EDITAVEIS}


def _base_no_protocolo(d, sigla):
    """Base nova é decisão de escopo: `iniciar` só aceita sigla da tabela de bases."""
    todas = [b["sigla"] for b in d["bases"]]
    if sigla not in todas:
        raise Uso(f"base {sigla!r} não consta da tabela de bases do protocolo ({todas}): base "
                  f"nova é decisão de escopo e precisa primeiro ser registrada no protocolo")


def _fonte_inexistente(ctx, sigla, pasta):
    """`iniciar` não sobrescreve a pasta da base que já existe."""
    if pasta.exists():
        raise Uso(f"a pasta da base {ctx.config.busca(sigla)}/ já existe; nada foi gravado")


def cria_pasta_atomica(pasta, textos):
    """Cria `pasta` com os arquivos `{nome: texto}` de uma vez: grava numa pasta temporária
    ao lado e a renomeia, de modo que a pasta não existe pela metade."""
    import shutil                                                   # noqa: PLC0415
    import tempfile                                                 # noqa: PLC0415
    pasta.parent.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix=f".{pasta.name}-", dir=pasta.parent))
    try:
        for nome, texto in textos.items():
            (tmp / nome).write_text(texto, encoding="utf-8")
        os.rename(tmp, pasta)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


def inicia(ctx, sigla, saida=print):
    d = ctx.protocolo()
    _base_no_protocolo(d, sigla)
    pasta = RAIZ / ctx.config.busca(sigla)
    _fonte_inexistente(ctx, sigla, pasta)
    cria_pasta_atomica(pasta, {G.arquivo(papel): texto
                               for papel, texto in textos_inicio(d, sigla).items()})
    saida(f"Criada a pasta da base {ctx.config.busca(sigla)}/, com "
          f"{', '.join(G.arquivo(p) for p in G.ARQUIVOS_EDITAVEIS)}; o "
          f"{G.arquivo('procedimento')} sai de `python3 -m rsl base gerar {sigla} "
          f"--gravar`. Os campos {G.PENDENTE} são a lista de trabalho; a base fica reprovada "
          f"até não restar nenhum (`python3 -m rsl documentos validar`).")
    return Saida.OK


def cmd_iniciar(ctx, a):
    return inicia(ctx, a.sigla)
