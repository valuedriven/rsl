"""`buscas iniciar`: a pasta de uma base nova, com os três arquivos editáveis."""

from ..dominio.revocacao import CATEGORIAS_MINIMAS
from . import esquema as A
from ..arquivos import grava_pasta
from ..erros import Uso
from ..saida import Saida, registra_resumo

def _toml_texto(v):
    """String TOML entre aspas, na forma dos modelos da gramática: o `literal` do pacote
    escreve a forma multilinha e mudaria o texto dos arquivos iniciais."""
    return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'


def textos_inicio(d, sigla):
    """{papel: texto} dos três arquivos editáveis da pasta de uma base nova, pelos modelos
    da gramática: o derivável do protocolo, do quadro e do arquivo de sementes preenchido, o
    resto com a marca PENDENTE."""
    b = next(x for x in d["bases"] if x["sigla"] == sigla)
    P = _toml_texto(A.PENDENTE)
    sintaxe = "\n".join(
        f"[[sintaxe]]\nelemento = {_toml_texto(c)}\ncategoria = {_toml_texto(c)}\n"
        f"sondagem = {P}\n" for c in CATEGORIAS_MINIMAS)
    capacidades = "\n".join(f"[adaptador.{c}]\nelemento = {P}\n"
                            for c in A.CAPACIDADES)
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
    comum = {"nome": b["nome"], "bd": b["id"], "sigla": sigla, "pendente": A.PENDENTE}
    return {papel: A.MODELOS_INICIO[papel].format(
        natureza=A.NATUREZA_INICIO[papel], arquivo=A.arquivo(papel), sintaxe=sintaxe,
        capacidades=capacidades, criterios="\n".join(criterios), idiomas=idiomas,
        composicao=composicao, expressoes=expressoes, sementes=sementes, **comum)
        for papel in A.ARQUIVOS_EDITAVEIS}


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
    grava_pasta(pasta, textos)


def inicia(ctx, sigla, gravar=True, saida=print):
    d = ctx.protocolo()
    _base_no_protocolo(d, sigla)
    pasta = ctx.config.raiz / ctx.config.busca(sigla)
    _fonte_inexistente(ctx, sigla, pasta)
    arquivos = ", ".join(A.arquivo(p) for p in A.ARQUIVOS_EDITAVEIS)
    if not gravar:
        saida(f"Sem --gravar: seria criada a pasta da base {ctx.config.busca(sigla)}/, com "
              f"{arquivos}; nada foi criado.")
        registra_resumo(f"conferido: pasta da base {sigla} a criar com "
                        f"{len(A.ARQUIVOS_EDITAVEIS)} arquivo(s); ensaio, nada foi criado")
        return Saida.OK
    cria_pasta_atomica(pasta, {A.arquivo(papel): texto
                               for papel, texto in textos_inicio(d, sigla).items()})
    saida(f"Criada a pasta da base {ctx.config.busca(sigla)}/, com "
          f"{arquivos}; o "
          f"{A.arquivo('procedimento')} sai de `python3 -m rsl buscas gerar --base {sigla} "
          f"--gravar`. Os campos {A.PENDENTE} são a lista de trabalho; a base fica reprovada "
          f"até não restar nenhum (`python3 -m rsl buscas validar --base {sigla}`).")
    registra_resumo(f"gerado: pasta da base {sigla}, com "
                    f"{len(A.ARQUIVOS_EDITAVEIS)} arquivo(s) editáveis")
    return Saida.OK


def cmd_iniciar(ctx, a):
    return inicia(ctx, a.base, gravar=a.gravar)
