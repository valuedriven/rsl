"""`termos validar`: o comando único do controle terminológico.

Uma execução percorre seis fases:

1. consistência interna do quadro e do registro, com as mesmas funções de `documentos
   conferir` (repetição, linha esperada, domínio, sincronia) e a atribuição única;
2. padronização da forma (número, hífen, caixa), só proposta (`padronizacao.py`);
3. termos em outros idiomas, só impressos, para os termos consultados na execução com
   `--gravar` (`idiomas.py`);
4. busca de descritor e sinônimo nos instrumentos `Automático` planejados, na ordem da
   tabela, parando no primeiro descritor (`consulta.py`), só com `--gravar`;
5. gravação, só com `--gravar`: o registro, sincronizado com o quadro (`registro.py`),
   atômico e a cada N termos; depois, as ações sobre o quadro do protocolo (`quadro.py`) —
   substituir pelo termo adotado e mover para a linha esperada — com as STRs regeneradas;
6. listagem, só das pendências: o que reprova, os pareceres a dar, os termos aguardando
   consulta, as propostas e as ações sobre o quadro. De cada termo, só o primeiro dos
   termos recomendados; a lista inteira fica no registro.

Sem `--gravar` (ou com `--listar`), nenhuma requisição é feita e nada é gravado. O código de
saída segue `documentos conferir`: o da fase 1; padronização e outros idiomas nunca o mudam.

CONGELAMENTO: termo com `consultado_em` não é consultado de novo, com ou sem parecer. Para
reconsultar, o pesquisador apaga os campos do script da tabela. O termo interrompido por
fonte externa não recebe `consultado_em`, e os resultados parciais dele são descartados.
A mudança de instrumentos ou de `Caminho` não reabre termo: o congelado com resultado
(recomendado ou sugerido) de instrumento que deixou de ser planejado é relatado; a mudança de
endereço de um instrumento que continua planejado e o acréscimo de instrumento a uma faceta
não são detectáveis (o registro não guarda a URL nem os instrumentos planejados na consulta),
e a ajuda do comando declara o limite.

FRONTEIRA DE USO: o parecer e a escolha do termo são atos do pesquisador — salvo, por
decisão do pesquisador (2026-11-30), o parecer `ok` do termo consultado sem sugestões e, com
parecer `ok`, recomendação e termo adotado vazio, a adoção do termo recomendado de forma
diferente da do quadro, sempre sem sobrescrever o que o pesquisador preencheu. Por decisão
do pesquisador (2026-12-01), o `--gravar` aplica ao quadro as consequências desses atos
(substituir pelo termo adotado, mover para a linha esperada) e regenera as STRs; a ação que
repetiria termo do quadro, e a linha do termo com parecer `não`, ficam para decidir à mão.
O protocolo é relido antes de gravar: se mudou durante a execução, nada é gravado nele.
"""

import datetime

from ..config import relativo
from ..erros import FonteExterna, ProtocoloInvalido
from . import idiomas
from . import registro as R
from . import quadro as Q
from .consulta import Rede, consulta_termo
from .planejamento import STATUS_MANUAL, automaticos, manuais

GRAVA_A_CADA = 10


def agora():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


# --------------------------------------------------------------- fase 4: consulta
def pendentes(d, tabelas, congelamento=True):
    """Tabelas a consultar: termo com instrumento `Automático` planejado e sem
    `consultado_em`. `congelamento=False` desliga a regra (para o autoteste provar que o caso
    falharia)."""
    return [t for t in tabelas if automaticos(d, t["faceta"], t["idioma"])
            and (not congelamento or not R.consultado(t))]


def consulta_pendentes(d, tabelas, chamar, grava, emite=print, parada=True,
                       congelamento=True):
    """Consulta, um termo por vez, as tabelas pendentes, atualizando-as no lugar, e chama
    `grava()` a cada GRAVA_A_CADA termos e ao fim. Devolve as tabelas consultadas. Na falha
    de fonte externa, grava o que já foi consultado e levanta FonteExterna; o termo
    interrompido fica aguardando consulta, sem resultado parcial."""
    lista = pendentes(d, tabelas, congelamento)
    feitas = []
    for k, t in enumerate(lista):
        try:
            campos = consulta_termo(t["termo"], automaticos(d, t["faceta"], t["idioma"]),
                                    chamar, parada)
        except FonteExterna as e:
            grava()
            raise FonteExterna(
                f"termo {t['termo']!r} ({t['faceta']}, {t['idioma']}): {e}. Validação "
                f"interrompida sem nova tentativa; {len(feitas)} termo(s) consultado(s) e "
                f"gravado(s) nesta execução, {len(lista) - k} sem consulta (inclusive este, "
                f"que fica aguardando consulta).") from None
        for c in R.CAMPOS_SCRIPT:
            t.pop(c, None)
        t.update({c: v for c, v in campos.items() if v})
        t["consultado_em"] = agora()
        if R.sem_sugestoes(t) and not R.parecer(t):
            # Decisão do pesquisador: termo consultado sem sugestão recebe o parecer `ok`.
            t["parecer_ReT"] = R.PARECER_OK
        feitas.append(t)
        rec = t.get("recomendacao")
        emite(f"[{len(feitas):>3}] {t['faceta']} {t['idioma']} {t['termo'][:44]!r}: "
              + (f"{rec}: {t['termos_recomendados'][0]}" if rec
                 else "sem sugestões (parecer ok)" if R.sem_sugestoes(t)
                 else f"sem recomendação, {len(t['termos_recomendados'])} termo(s) "
                      f"sugerido(s)"))
        if len(feitas) % GRAVA_A_CADA == 0:
            grava()
    grava()
    return feitas


# --------------------------------------------------------------- fase 1: consistência
def consistencia(ctx, d):
    """Problemas da fase 1: as regras de `documentos conferir` sobre o quadro e o registro
    (`coerencia.problemas_classificacao`) e a atribuição única do quadro."""
    from ..coerencia import Problema, Resultado, problemas_classificacao  # noqa: PLC0415
    from ..geracao import problemas_atribuicao                      # noqa: PLC0415
    return Resultado(list(problemas_classificacao(ctx, d)) +
                     [Problema(x) for x in problemas_atribuicao(d)])


# --------------------------------------------------------------- fase 6: listagem
def acoes(d, tabelas):
    """[texto] das ações sobre o quadro: as que o `--gravar` aplica e, com o motivo, as que
    ficam para decidir à mão (`quadro.planeja`)."""
    plano = Q.planeja(d, tabelas)
    return plano.aplicaveis + plano.a_decidir


def _primeiro(t):
    """O primeiro dos termos recomendados e quantos outros ficam no registro."""
    itens = t.get("termos_recomendados") or []
    if not itens:
        return ""
    resto = len(itens) - 1
    return itens[0] + (f" (+{resto} no registro)" if resto else "")


def _secao(emite, titulo, itens):
    if itens:
        emite(f"\n{titulo}:")
        for x in itens:
            emite(f"  - {x}")
    return bool(itens)


def listagem(ctx, d, tabelas, emite=print, gravou=False, fase3=None, aplicadas=None):
    """Imprime só as pendências e devolve o código da fase 1. `aplicadas`: com `--gravar`,
    (ações aplicadas ao quadro, motivo da recusa da gravação do protocolo ou None)."""
    from ..coerencia import divergencias_estritas, validacao_completa  # noqa: PLC0415
    from ..erros import ProtocoloInvalido                           # noqa: PLC0415
    from ..flexao import le_excecoes                                # noqa: PLC0415
    from .padronizacao import propostas                             # noqa: PLC0415
    caminho = relativo(ctx.config.caminho("dados.validacao"))
    aguardando = pendentes(d, tabelas)
    sem_parecer = [t for t in tabelas if R.consultado(t) and not R.parecer(t)]
    emite(f"CONTROLE TERMINOLÓGICO — {caminho}: {len(tabelas)} termo(s), "
          f"{len(aguardando)} aguardando consulta, {len(sem_parecer)} sem parecer"
          + (" (gravado nesta execução)." if gravou else " (nada gravado; nenhuma requisição)."))
    houve = False

    problemas = consistencia(ctx, d)
    houve |= _secao(emite, "Reprova (as regras de `documentos conferir`)",
                    [str(p) for p in problemas])
    if not validacao_completa(d, tabelas):
        n = len(divergencias_estritas(d, tabelas))
        if n:
            emite(f"\n{n} divergência(s) da linha \"Descritores correspondentes\" só "
                  f"relatada(s) até todo termo ter parecer (detalhe em `documentos conferir`).")
            houve = True

    houve |= _secao(emite, "Pareceres a dar (`parecer_ReT` = ok ou não)", [
        f"{R.nome(t)}: " + (f"{t['recomendacao']} — " if t.get("recomendacao")
                            else "sem recomendação — ") + _primeiro(t)
        for t in sem_parecer])
    houve |= _secao(emite, "Aguardando consulta (`--gravar`)", [
        f"{R.nome(t)}: " + ", ".join(i["sigla"] for i in automaticos(d, t["faceta"],
                                                                    t["idioma"]))
        for t in aguardando])
    houve |= _secao(emite, "Validação manual", [
        f"{R.nome(t)}: {STATUS_MANUAL} em {m['sigla']}"
        for t in tabelas if not R.parecer(t) for m in manuais(d, t["faceta"], t["idioma"])])
    congelados = []
    for t in tabelas:
        if not R.consultado(t):
            continue
        planejados = {i["sigla"] for i in automaticos(d, t["faceta"], t["idioma"])}
        fora = sorted(R.siglas(t) - planejados)
        if fora:
            congelados.append(f"{R.nome(t)}: CONGELADO em instrumento que já não é planejado "
                              f"({', '.join(fora)}); reconsultar apagando os campos do script")
    houve |= _secao(emite, "Congelados em instrumento retirado", congelados)

    if not gravou:
        houve |= _secao(emite, "Termos a adotar no próximo `--gravar` (parecer ok, "
                               "recomendação, termo adotado vazio)",
                        [f"{R.nome(t)} → {a!r}" for t in tabelas
                         if (a := R.adota(dict(t)))])
    plano = Q.planeja(d, tabelas)
    if aplicadas is not None:
        feitas, recusa = aplicadas
        houve |= _secao(emite, "Aplicado ao quadro do protocolo nesta execução", feitas)
        if recusa:
            emite(f"\nProtocolo não gravado: {recusa}")
            houve = True
        houve |= _secao(emite, "Ações sobre o quadro não aplicadas", plano.aplicaveis)
    else:
        houve |= _secao(emite, "O próximo `--gravar` aplica ao quadro", plano.aplicaveis)
    houve |= _secao(emite, "A decidir à mão no quadro", plano.a_decidir)

    try:
        achados = propostas(d, le_excecoes(ctx))
    except ProtocoloInvalido as e:
        achados = [f"não avaliada: arquivo de exceções de flexão ilegível ({e})"]
    houve |= _secao(emite, "Padronização da forma (proposta; não reprova)", achados)
    if fase3:
        emite("\nTermos em outros idiomas (impressos; nunca gravados):")
        for x in fase3:
            emite(f"  {x}")
        houve = True
    if not houve:
        emite("Nada pendente.")
    return problemas.codigo


# ----------------------------------------------------------------------- comando
def edita_protocolo(ctx, d, tabelas, emite=print):
    """Aplica ao protocolo as ações do plano e regenera as STRs. Devolve (contexto, d,
    tabelas, aplicadas, recusa): sem gravação, os de entrada e o motivo da recusa (ou None
    quando não há ação)."""
    from ..geracao import grava_atomico, problemas_atribuicao, regrava  # noqa: PLC0415
    plano = Q.planeja(d, tabelas)
    if not plano.muda:
        return ctx, d, tabelas, [], None
    caminho = ctx.config.protocolo()
    try:
        novo = Q.texto_com(ctx.texto, d, plano.linhas)
        d2 = ctx.com_texto(novo).protocolo()
    except (ValueError, ProtocoloInvalido) as e:
        return ctx, d, tabelas, [], f"o quadro editado não se relê ({e}); nada foi gravado."
    relido = {f["id"]: f["linhas"] for f in d2["tabelas"]}
    if relido != plano.linhas:
        return ctx, d, tabelas, [], ("o quadro relido difere do planejado; nada foi gravado "
                                     "no protocolo.")
    if problemas_atribuicao(d2):
        return ctx, d, tabelas, [], ("o quadro editado violaria a atribuição única; nada foi "
                                     "gravado no protocolo.")
    try:
        novo = regrava(novo, d2)
    except ProtocoloInvalido as e:
        return ctx, d, tabelas, [], f"as STRs não se regeneram ({e}); nada foi gravado."
    with open(caminho, encoding="utf-8", newline="") as fh:
        bruto = fh.read()
    if bruto.replace("\r\n", "\n") != ctx.texto:
        return ctx, d, tabelas, [], ("o protocolo mudou durante a execução; nada foi gravado "
                                     "nele. Rodar `--gravar` de novo.")
    grava_atomico(caminho, novo.replace("\n", "\r\n") if "\r\n" in bruto else novo)
    ctx2 = ctx.com_texto(novo)
    d2 = ctx2.protocolo()
    return ctx2, d2, R.sincroniza(d2, plano.tabelas), plano.aplicaveis, None


def cmd_validar(ctx, a, chamar=None, emite=print):
    """`termos validar [--gravar] [--listar]`. `chamar` injeta respostas no autoteste."""
    d = ctx.protocolo()
    caminho = ctx.config.caminho("dados.validacao")
    lidas = R.le(ctx.texto_validacao, relativo(caminho))
    tabelas = R.sincroniza(d, lidas)
    if not getattr(a, "gravar", False):
        return listagem(ctx, d, tabelas, emite)

    rede = Rede(chamar) if chamar is not None else Rede()
    if chamar is not None:
        rede.pausa = 0
    erro, linhas3, adotados = None, [], []

    def grava():
        # Parecer `ok` com recomendação e sem termo adotado: adota-se o termo recomendado,
        # quando a forma dele difere da do quadro (`registro.adota`).
        adotados.extend((t, a) for t in tabelas if (a := R.adota(t)))
        R.grava(caminho, tabelas)

    try:
        feitas = consulta_pendentes(d, tabelas, rede, grava, emite)
    except FonteExterna as e:
        erro, feitas = e, []
    for t, a in adotados:
        emite(f"termo adotado (termo recomendado, parecer ok): {R.nome(t)} → {a!r}")
    if erro is None:
        com_rec = [(t["faceta"], t["idioma"], t["termo"]) for t in feitas
                   if t.get("recomendacao")]
        try:
            idiomas.propostas(d, com_rec, rede, linhas3.append)
        except FonteExterna as e:
            erro = FonteExterna(f"fase de outros idiomas: {e}. O registro já foi gravado; "
                                f"os candidatos não são gravados e saem de novo só se o "
                                f"termo for reconsultado.")
    ctx2, d2, tabelas2, aplicadas, recusa = edita_protocolo(ctx, d, tabelas, emite)
    if aplicadas:
        R.grava(caminho, tabelas2)
    codigo = listagem(ctx2.com_validacao(R.escreve(tabelas2)), d2, tabelas2, emite,
                      gravou=True, fase3=linhas3, aplicadas=(aplicadas, recusa))
    if erro is not None:
        raise erro
    return codigo
