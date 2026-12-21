"""Cópias do protocolo em memória, sobre o dado TOML dos dez arquivos.

O dado é `{chave: dado lido}` (`tomllib`) dos arquivos de `[protocolo]`. O caso copia o dado
(`copia`), altera a estrutura localizada pelo dado lido (a faceta "última", o critério
"primeiro"), nunca por literal do texto vigente, e lê ou confere a cópia (`com_dados`), que
`toml_texto` escreve. Substitui a edição de célula e de linha do Markdown: a forma do documento
deixou de ser contrato do leitor (`arquivos-do-protocolo`).
"""

import copy
import tomllib

from ..dominio.controle_terminologico import SEM_EQUIVALENTE
from .. import arquivos as A
from ..coerencia import conferir
from ..erros import ProtocoloInvalido
from ..protocolo_legivel import monta


def dados(ctx):
    """Cópia editável do dado dos dez arquivos do protocolo, `{chave: dado}`."""
    return {c: tomllib.loads(t) for c, t in ctx.arquivos_do_protocolo.items()}


def copia(dado):
    return copy.deepcopy(dado)


def com_dados(ctx, novos):
    """Cópia do contexto com os arquivos de `novos` em memória; só os que diferem do protocolo
    em uso mudam. Cada valor é o dado lido (escrito por `toml_texto`) ou o texto TOML do
    arquivo, tal como fica em disco (`textos`, `troca_valor`)."""
    em_uso = ctx.arquivos_do_protocolo
    atuais = None
    original = ctx
    for c, d in novos.items():
        if c not in em_uso:
            continue
        if isinstance(d, str):
            if d != em_uso[c]:
                ctx = ctx.com_arquivo(c, d)
            continue
        atuais = atuais or dados(ctx)
        if d != atuais[c]:
            ctx = ctx.com_arquivo(c, A.documento(d))
    return _com_o_legivel_em_dia(original, ctx)


def _com_o_legivel_em_dia(original, ctx):
    """O protocolo legível acompanha a cópia: o caso muda o dado e confere o que ele quer
    conferir, e o gerado defasado (que é o que `protocolo-legivel` prova) não se soma ao
    resultado. A cópia que a leitura reprova fica como está."""
    modelo = original.texto_modelo_protocolo
    if ctx is original or original.texto_relato != monta(original.arquivos_do_protocolo,
                                                        modelo):
        return ctx
    try:
        return ctx.com_relato(monta(ctx.arquivos_do_protocolo,
                                    ctx.texto_modelo_protocolo))
    except ProtocoloInvalido:
        return ctx


def textos(ctx):
    """Cópia dos textos dos dez arquivos, `{chave: texto}`: a base do caso que prova a
    gravação byte a byte."""
    return dict(ctx.arquivos_do_protocolo)


def troca_valor(X, chave, caminho, novo):
    """Cópia de `X` (textos) com o valor de `caminho` (`toml_edicao`) do arquivo `chave` trocado
    por `novo` (valor Python), sem tocar no resto do texto."""
    from .. import arquivos as E                                     # noqa: PLC0415
    m = dict(X)
    m[chave] = E.troca(X[chave], caminho, A.valor(novo))
    return m


def troca_string(X, fid, funcao):
    """Cópia de `X` (textos) com a STR da faceta `fid` trocada por `funcao(STR atual)`."""
    dado = tomllib.loads(X["expressoes"])
    i = next(k for k, x in enumerate(dado["strings"]) if x["faceta"] == fid)
    return troca_valor(X, "expressoes", ("strings", i, "string"),
                       funcao(dado["strings"][i]["string"]))


def troca_lista(X, fid, linha_interna, idioma, funcao):
    """Cópia de `X` (textos) com a lista do quadro trocada por `funcao(lista atual)`."""
    dado = tomllib.loads(X["controle_terminologico"])
    i = next(k for k, q in enumerate(dado["quadros"]) if q["faceta"] == fid)
    return troca_valor(X, "controle_terminologico", ("quadros", i, linha_interna, idioma),
                       list(funcao(list(dado["quadros"][i][linha_interna][idioma]))))


def igual(D):
    """Cópia de `D` que difere dele só pela marca: o caso cujo defeito está fora do protocolo
    (no registro, na configuração) passa ao `Grupo.espera` um mutante distinto do original, e
    `com_dados` o lê como o mesmo protocolo."""
    return {**D, "_mesmo_protocolo": True}


def muta(base, mutar):
    """Cópia de `base` alterada por `mutar(cópia)`; None quando `mutar` devolve False (a
    mutação não se aplica ao protocolo corrente)."""
    m = copia(base)
    return None if mutar(m) is False else m


def conferir_dados(ctx):
    """Executor de mutação no protocolo: `conferir` sobre a cópia."""
    return lambda mutante: conferir(com_dados(ctx, mutante))


def le_dados(ctx):
    """Executor de leitura: o protocolo lido da cópia."""
    return lambda mutante: com_dados(ctx, mutante).protocolo()


# ---------------------------------------------------------------- localização no dado
def quadro(D, fid):
    """A tabela `[[quadros]]` da faceta `fid`."""
    return next(q for q in D["controle_terminologico"]["quadros"] if q["faceta"] == fid)


def string(D, fid):
    """A tabela `[[strings]]` da faceta `fid`."""
    return next(s for s in D["expressoes"]["strings"] if s["faceta"] == fid)


def expressao(D, ident):
    return next(x for x in D["expressoes"]["expressoes"] if x["id"] == ident)


def parametro(D, nome):
    return next((p for p in D["expressoes"].get("parametros", []) if p["parametro"] == nome),
                None)


def criterio(D, ident):
    return next(c for c in D["criterios"]["criterios"] if c["id"] == ident)


def base(D, sigla):
    return next(b for b in D["fontes"]["bases"] if b["sigla"] == sigla)


def instrumento(D, sigla):
    return next(i for i in D["controle_terminologico"]["instrumentos"] if i["sigla"] == sigla)


def faceta(D, fid):
    return next(f for f in D["questoes"]["facetas"] if f["id"] == fid)


def linha(D, fid, linha_interna, idioma):
    """A lista de termos de uma célula do quadro (linha pelo nome interno, idioma)."""
    return quadro(D, fid)[linha_interna][idioma]


def troca_termo(D, fid, linha_interna, idioma, termos):
    """Troca a lista de termos de uma célula do quadro."""
    quadro(D, fid)[linha_interna][idioma] = list(termos)


def marca_sem_equivalente(D, fid, linha_interna, idioma):
    troca_termo(D, fid, linha_interna, idioma, [SEM_EQUIVALENTE])


def edita_celula(D, fid, linha_interna, idioma, funcao):
    """Cópia de `D` com a célula do quadro trocada por `funcao(lista atual)`."""
    m = copia(D)
    q = quadro(m, fid)[linha_interna]
    q[idioma] = list(funcao(list(q[idioma])))
    return m


# ------------------------------------------------------------- cópia em disco
def caminhos(cfg):
    """`{chave: caminho absoluto}` dos dez arquivos da configuração `cfg`."""
    return cfg.arquivos_do_protocolo()


def em_disco(cfg):
    """O dado dos dez arquivos como estão no disco da configuração `cfg`."""
    return {c: tomllib.loads(p.read_text(encoding="utf-8")) for c, p in caminhos(cfg).items()}


def bytes_em_disco(cfg):
    """Os bytes dos dez arquivos, na ordem das chaves: provar que nada foi regravado."""
    return tuple(p.read_bytes() for p in caminhos(cfg).values())


def grava(cfg, D):
    """Escreve no disco de `cfg` os arquivos de `D` (dado ou texto) que diferem do que lá
    está."""
    for c, p in caminhos(cfg).items():
        if c not in D:
            continue
        no_disco = p.read_text(encoding="utf-8")
        if isinstance(D[c], str):
            if D[c] != no_disco:
                p.write_text(D[c], encoding="utf-8")
        elif D[c] != tomllib.loads(no_disco):
            p.write_text(A.documento(D[c]), encoding="utf-8")


def texto_em_disco(cfg):
    """Os textos dos dez arquivos no disco de `cfg`, juntos: procurar o que se gravou."""
    return "\n".join(p.read_text(encoding="utf-8") for p in caminhos(cfg).values())


def regrava_strings(ctx, D):
    """Cópia de `D` com as STRs de `[protocolo] expressoes` regeneradas do quadro de `D`, pelo
    gravador do projeto (`geracao.regrava_toml`)."""
    from ..geracao import regrava_toml                              # noqa: PLC0415
    from ..dominio.termos import le_excecoes                        # noqa: PLC0415
    m = copia(D)
    novo = com_dados(ctx, D)
    m["expressoes"] = tomllib.loads(regrava_toml(A.documento(D["expressoes"]),
                                                 novo.protocolo(), le_excecoes(novo)))
    return m


def prosa(ctx):
    """Todo valor de texto dos dez arquivos, como lido (sem o escape do TOML), um por linha:
    o que um relatório pode transcrever do protocolo."""
    saida = []

    def junta(v):
        if isinstance(v, str):
            saida.append(v)
        elif isinstance(v, dict):
            for x in v.values():
                junta(x)
        elif isinstance(v, list):
            for x in v:
                junta(x)
    junta(dados(ctx))
    return "\n".join(saida)


def sem_exclusao(ctx):
    """Cópia de `ctx` sem exclusão, seja qual for o estado do projeto: sem a seção
    `[excluidos]`, sem a STRX nas strings e sem as tabelas de termo excluído no arquivo de
    termos. É a base dos casos que provam o comportamento sem termo excluído, ou que injetam o
    seu próprio: o termo que o pesquisador exclui no projeto não altera o que eles provam."""
    from ..dominio.termos import FACETA_EXCLUIDOS                   # noqa: PLC0415
    from ..termos import registro as R                              # noqa: PLC0415
    D = dados(ctx)
    D["controle_terminologico"].pop("excluidos", None)
    strings = D["expressoes"].get("strings") or []
    D["expressoes"]["strings"] = [s for s in strings if s.get("faceta") != FACETA_EXCLUIDOS]
    preambulo, blocos = R._blocos_do_texto(ctx.texto_termos)
    mantidos = [b for tp, b in blocos
                if tp != "termos" or (R._chave_do_bloco(b)[1] or {}).get("faceta")
                != FACETA_EXCLUIDOS]
    return com_dados(ctx.com_termos(preambulo + "".join(mantidos)), D)
