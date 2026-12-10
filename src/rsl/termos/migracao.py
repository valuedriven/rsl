"""`termos migrar`: a conversão única dos arquivos anteriores para os dois arquivos novos.

Lê o registro da validação e o arquivo de exceções de flexão anteriores só dos argumentos
(`--de-validacao`, `--de-flexoes`), com a configuração por entidade, e produz:

- o registro de consultas (`[execucao] consultas`), com os campos do script;
- o arquivo de termos (`[protocolo] termos`), com os campos do pesquisador (recusa, termo
  adotado, aceite) e a contagem de cada exceção de termo do quadro;
- `[[formas_da_base]]` no `adaptador.toml` de cada base, para o termo das listas da
  `estrategia.toml` que não está no quadro da faceta (as listas não mudam).

Preserva todo valor. A exceção de termo fora do quadro e a tabela do registro anterior sem
termo no quadro são listadas e não migradas. Sem `--gravar`, só exibe; com `--gravar`, grava
tudo ou nada. Recusa quando um arquivo de destino já existe, e nunca apaga os anteriores.
Ao fim, lista as palavras candidatas (`flexao.relatos_de_contagem`).
"""

import pathlib
import re

from .. import gramatica as G
from .. import adaptadores as A
from ..arquivos import TOMLDecodeError, grava_varios, le_toml
from ..erros import DadosInvalidos, Uso
from ..markdown import normaliza_termo
from ..saida import Saida
from . import registro as R

_ANTIGOS_RET = {"parecer_ReT": "aceite_ReT"}


def _le_toml(caminho, rotulo):
    caminho = pathlib.Path(caminho)
    if not caminho.is_file():
        raise DadosInvalidos(f"{rotulo}: {caminho} não existe")
    try:
        return le_toml(caminho.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, TOMLDecodeError) as e:
        raise DadosInvalidos(f"{rotulo}: {caminho} ilegível ({e})") from None


def _tabela_anterior(t, onde):
    """A tabela do registro anterior na forma atual (nomes novos), com os campos do script e
    os do pesquisador. O layout mais antigo (`termo`, `termos_recomendados`, `parecer_ReT`) se
    converte; campo que não conhece reprova, nomeando a tabela."""
    novo = {}
    for campo, valor in t.items():
        if campo == "termo":
            novo["termo_informado"] = valor
        elif campo == "termos_recomendados":
            novo["termos_localizados"] = valor
        elif campo == "parecer_ReT":
            v = str(valor).strip().casefold()
            if v == "ok":
                novo["aceite_ReT"] = True
            elif v == "não":
                novo["aceite_ReT"] = False
        elif campo in R.CAMPOS:
            novo[campo] = valor
        else:
            raise DadosInvalidos(f"{onde}: campo {campo!r} desconhecido no registro anterior")
    for campo in R.CAMPOS_ID:
        if not isinstance(novo.get(campo), str) or not novo[campo].strip():
            raise DadosInvalidos(f"{onde}: falta a identificação `{campo}`")
    if isinstance(novo.get("aceite_ReT"), str):
        if novo["aceite_ReT"].strip():
            raise DadosInvalidos(f"{onde}: `aceite_ReT` {novo['aceite_ReT']!r} fora do domínio")
        del novo["aceite_ReT"]
    return novo


def le_anteriores(de_validacao, de_flexoes):
    """([tabelas do registro anterior], [exceções do arquivo anterior])."""
    dado = _le_toml(de_validacao, "registro da validação anterior")
    tabelas = [_tabela_anterior(t, f"{de_validacao}: termos[{i}]")
               for i, t in enumerate(dado.get("termos", []), 1)]
    exc = _le_toml(de_flexoes, "arquivo de exceções de flexão anterior")
    return tabelas, list(exc.get("excecoes", []))


def converte(d, tabelas, excecoes):
    """(visão combinada do quadro, não migradas) a partir dos arquivos anteriores. A visão tem
    uma tabela por termo do quadro, com os campos do script, os do pesquisador e a contagem."""
    quadro = {R.chave(*x): x for x in R.termos_do_quadro(d)}
    por_chave = {R.chave_de(t): t for t in tabelas}
    nao = []
    for k, t in por_chave.items():
        if k not in quadro:
            nao.append(f"tabela do registro anterior sem termo no quadro: "
                       f"{t['termo_informado']!r} ({t['faceta']}, {t['idioma']})")
    por_termo = {}
    for fid, idioma, termo in quadro.values():
        por_termo.setdefault((normaliza_termo(termo), idioma), []).append(termo)
    contagens = {}
    for e in excecoes:
        chave = (normaliza_termo(e["termo"]), e["idioma"])
        if chave not in por_termo:
            nao.append(f"exceção de flexão de termo fora do quadro: {e['termo']!r} "
                       f"({e['idioma']}), {e['tipo']}")
            continue
        contagens[chave] = e
    saida = []
    for k, (fid, idioma, termo) in quadro.items():
        item = {c: v for c, v in por_chave.get(k, {}).items()}
        item.update({"faceta": fid, "idioma": idioma, "termo_informado": termo})
        e = contagens.get((normaliza_termo(termo), idioma))
        if e is not None:
            item["contagem"] = e["tipo"]
            item["origem"] = e["origem"]
            if e.get("formas"):
                item["formas"] = list(e["formas"])
        saida.append(item)
    return saida, nao


def _listas(ctx, sigla):
    """[(lista, faceta, termos, rotulo)] das listas da `estrategia.toml` da base que trazem
    termos escritos à mão."""
    pasta = ctx.config.fonte(sigla)
    bruta = ctx.fonte_bruta(sigla, pasta)
    texto = ((bruta or {}).get("arquivos") or {}).get("estrategia")
    if not texto:
        return []
    dado = le_toml(texto) if isinstance(texto, str) else texto
    saida = []
    for lista in ("radical", "subconjuntos", "curadas"):
        for x in dado.get(lista, []):
            saida.append((lista, x.get("faceta"), list(x.get("termos", [])),
                          x.get("rotulo", "")))
    return saida


def _numero_do_quadro(ctx, d):
    """{(faceta): conjunto de formas normalizadas do quadro, com as de número}."""
    from ..flexao import Indecidivel, formas, le_excecoes          # noqa: PLC0415
    exc = le_excecoes(ctx)
    saida = {}
    for f in d["tabelas"]:
        conj = saida.setdefault(f["id"], set())
        for idioma in d["idiomas"]:
            for t in f["termos"][idioma]:
                conj.add(normaliza_termo(t))
                try:
                    conj |= {normaliza_termo(x) for x, _ in formas(t, idioma, exc)}
                except Indecidivel:
                    pass
    return saida


def _motivo(rotulo, forma):
    """O motivo extraído do rótulo da lista: o trecho que cita a forma; PENDENTE sem ele."""
    if forma and f"`{forma}`" in rotulo:
        for trecho in re.split(r";\s*", rotulo):
            if f"`{forma}`" in trecho:
                return trecho.strip()
    return A.PENDENTE


def formas_fora_do_quadro(ctx, d):
    """{sigla: [(faceta, forma, motivo)]} dos termos das listas da `estrategia.toml` que não
    estão no quadro da faceta nem são forma de número de um termo dele, e que o `adaptador.toml`
    ainda não declara."""
    quadro = _numero_do_quadro(ctx, d)
    saida = {}
    for b in d["bases"]:
        sigla = b["sigla"]
        pasta = ctx.config.fonte(sigla)
        bruta = ctx.fonte_bruta(sigla, pasta) or {}
        adaptador = (bruta.get("arquivos") or {}).get("adaptador") or ""
        declaradas = set()
        if isinstance(adaptador, str) and adaptador.strip():
            for x in le_toml(adaptador).get("formas_da_base", []):
                declaradas.add((x.get("faceta"), normaliza_termo(x.get("forma", ""))))
        vistas, itens = set(), []
        for _, fid, termos, rotulo in _listas(ctx, sigla):
            for t in termos:
                chave = (fid, normaliza_termo(t))
                if chave in vistas or chave in declaradas:
                    continue
                if normaliza_termo(t) in quadro.get(fid, set()):
                    continue
                vistas.add(chave)
                itens.append((fid, t, _motivo(rotulo, t)))
        if itens:
            saida[sigla] = itens
    return saida


def _bloco_forma(faceta, forma, motivo):
    return (f"[[formas_da_base]]\nfaceta = {R._string(faceta)}\nforma = {R._string(forma)}\n"
            f"motivo = {R._string(motivo)}\n")


def cmd_migrar(ctx, a, emite=print):
    """`termos migrar --de-validacao ARQUIVO --de-flexoes ARQUIVO [--gravar]`."""
    d = ctx.protocolo()
    caminhos = ctx.caminhos_termos
    existentes = [c for c in caminhos if c.exists()]
    if existentes:
        emite(f"REPROVADO: a migração é única e o destino já existe: "
              f"{', '.join(ctx.config.relativo(c) for c in existentes)}; nada foi gravado.")
        return Saida.REPROVADO
    tabelas, excecoes = le_anteriores(a.de_validacao, a.de_flexoes)
    visao, nao = converte(d, tabelas, excecoes)
    formas = formas_fora_do_quadro(ctx, d)
    for t in visao:
        t.pop("_em", None)
    consultas = R.escreve_consultas(visao)
    termos, _, _ = R.sincroniza_texto_termos(None, visao)
    n_exc = sum(1 for t in visao if "contagem" in t)
    n_dec = sum(1 for t in visao if any(t.get(c) not in (None, "") for c in R.CAMPOS_RET))
    emite(f"MIGRAÇÃO — {len(visao)} termo(s) do quadro; {n_exc} contagem(ns) e {n_dec} "
          f"decisão(ões) para {ctx.config.relativo(caminhos.termos)}; "
          f"{sum(1 for t in visao if R.consultado(t))} consulta(s) para "
          f"{ctx.config.relativo(caminhos.consultas)}.")
    for x in nao:
        emite(f"  NÃO MIGRADA: {x}")
    escritas = [(caminhos.consultas, consultas), (caminhos.termos, termos)]
    for sigla, itens in formas.items():
        alvo = ctx.config.raiz / ctx.config.arquivo_da_base(sigla, "adaptador")
        atual = alvo.read_text(encoding="utf-8") if alvo.exists() else ""
        sep = "" if not atual or atual.endswith("\n\n") else ("\n" if atual.endswith("\n")
                                                              else "\n\n")
        novo = atual + sep + "\n".join(_bloco_forma(*x) for x in itens)
        escritas.append((alvo, novo))
        for fid, forma, motivo in itens:
            emite(f"  forma da base {sigla} {fid}: {forma!r} — motivo: {motivo}")
    if getattr(a, "gravar", False):
        grava_varios(escritas)
        emite("Gravado, tudo ou nada; os arquivos anteriores ficam no lugar.")
        ctx = ctx.com_validacao(R.Textos(consultas, termos))
    else:
        emite("Ensaio: nada gravado. Para gravar: `python3 -m rsl termos migrar "
              "--de-validacao <arquivo> --de-flexoes <arquivo> --gravar`.")
        ctx = ctx.com_validacao(R.Textos(consultas, termos))
    try:
        from ..flexao import relatos_de_contagem                     # noqa: PLC0415
        for tipo, texto in relatos_de_contagem(ctx, d):
            if tipo == "candidata":
                emite(f"  PALAVRA CANDIDATA: {texto}")
    except Exception as e:                                          # noqa: BLE001
        emite(f"  (palavras candidatas não calculadas: {e})")
    return Saida.OK
