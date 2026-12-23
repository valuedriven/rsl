"""`termos validar` e `termos buscar`: os dois comandos do controle terminológico.

O controle tem duas etapas e a aplicação da padronização. A etapa 1, do quadro completo,
reúne a consistência (fase 1), a padronização (fase 2) e a completude de idiomas: célula
vazia de idioma que não é o nativo, numa linha cuja célula nativa tem termo, é pendência. A
etapa 2, dos vocabulários controlados, reúne as fases 3 a 5. `termos padronizar` aplica ao
quadro as propostas de padronização com resposta única, sem rede. O Bloco 1 da listagem
se divide em 1.1 (consistência estrutural: duplicados, repetição, linha, atribuição única),
1.2 (célula pendente de idioma), 1.3 (singular e plural) e 1.4 (caixa, hífen e forma entre
idiomas). Com `termos buscar --gravar`, a ocorrência do Bloco 1.1 ou do Bloco 2
(dessincronia) trava toda a etapa 2: nada se consulta nem se grava, a saída nomeia cada uma
com o comando que a corrige e o código é REPROVADO. A dos Blocos 1.2 a 1.4 pula só os termos
dela (na célula pendente, os termos nativos da linha), que ficam aguardando consulta, e a
busca corre para os demais. A divergência só relatada (validação incompleta) e as
ocorrências do Bloco 3 não travam. A língua nativa é o primeiro idioma do quadro
(`dominio.controle_terminologico.lingua_nativa`); a célula com o marcador "sem equivalente"
não é pendência. A completude é conferida por célula e não pareia termos.

As fases:

1. consistência interna do quadro e do registro, com as mesmas funções de `documentos
   validar` (repetição, linha esperada, domínio, sincronia) e a atribuição única;
2. padronização da forma (número, hífen, caixa), só proposta (`padronizacao.py`);
3. termos em outros idiomas, só impressos, para os termos consultados na execução com
   `--gravar` (`idiomas.py`);
4. busca de descritor e sinônimo nos instrumentos `Automático` planejados, na ordem da
   tabela, parando no primeiro descritor (`consulta.py`), só com `--gravar`;
5. gravação, só com `--gravar`: o registro, sincronizado com o quadro (`registro.py`),
   atômico e a cada N termos; depois, as ações sobre o quadro do protocolo (`quadro.py`) —
   substituir pelo termo adotado e mover para a linha esperada — e a regeneração das STRs
   divergentes, mesmo sem ação no quadro;
6. listagem, só das pendências: o que reprova, os aceites a dar, os termos aguardando
   consulta, as propostas e as ações sobre o quadro. De cada termo, só o primeiro dos
   termos recomendados; a lista inteira fica no registro.

Sem `--gravar` (ou com `--listar`), nenhuma requisição é feita e nada é gravado. O código de
saída segue `protocolo validar --termos`: o da fase 1; padronização e outros idiomas nunca o mudam.

CONGELAMENTO: termo com `consultado_em` não é consultado de novo, com ou sem aceite. Para
reconsultar, o pesquisador apaga os campos do script da tabela. O termo interrompido por
fonte externa não recebe `consultado_em`, e os resultados parciais dele são descartados.
A mudança de instrumentos ou de `Caminho` não reabre termo: o congelado com resultado
(recomendado ou sugerido) de instrumento que deixou de ser planejado é relatado; a mudança de
endereço de um instrumento que continua planejado e o acréscimo de instrumento a uma faceta
não são detectáveis (o registro não guarda a URL nem os instrumentos planejados na consulta),
e a ajuda do comando declara o limite.

FRONTEIRA DE USO: o aceite e a escolha do termo são atos do pesquisador — salvo, por
decisão do pesquisador (2026-11-30), o `aceite_ReT = true` do termo consultado sem sugestões
e, com `aceite_ReT = true` e `termo_adotado` vazio, a adoção do `termo_recomendado` de forma
diferente da do quadro, sempre sem sobrescrever o que o pesquisador preencheu. Por decisão
do pesquisador (2026-12-01), o `--gravar` aplica ao quadro as consequências desses atos
(substituir pelo termo adotado, mover para a linha esperada) e regenera as STRs; a ação que
repetiria termo do quadro, e a linha do termo com `aceite_ReT = false`, ficam para decidir à mão.
O protocolo é conferido antes de gravar, contra o que a execução leu (`Contexto.grava_varios`): se mudou durante a execução, nada é gravado nele.
"""

import datetime

from ..dominio.termos import FACETA_EXCLUIDOS, le_excecoes
from ..dominio.controle_terminologico import (LINHAS, LINHAS_CT, R_DESCRITORES, R_LIVRE,
                                              R_RELACIONADOS, SEM_EQUIVALENTE,
                                              lingua_nativa)
from .. import achados as A
from ..achados import Problema, Resultado
from ..config import relativo
from ..erros import FonteExterna, FonteMudou, ProtocoloInvalido, Uso
from ..markdown import normaliza_termo
from ..saida import Saida, detalhe, imprime_json, registra_resumo, reprova
from . import consistencia as C
from . import idiomas
from . import manifesto as M
from . import padronizacao as P
from . import registro as R
from . import decisao as D
from . import quadro as Q
from .consulta import consulta_termo
from .padronizacao import caixa_baixa, singular
from .planejamento import STATUS_MANUAL, automaticos, manuais

GRAVA_A_CADA = 10


def agora():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


# --------------------------------------------------------------- fase 4: consulta
def pendentes(d, tabelas, congelamento=True):
    """Tabelas a consultar: termo com instrumento `Automático` planejado e sem
    `consultado_em`. `congelamento=False` desliga a regra (para o autoteste provar que o caso
    falharia)."""
    return [t for t in tabelas if t["faceta"] != FACETA_EXCLUIDOS
            and automaticos(d, t["faceta"], t["idioma"])
            and (not congelamento or not R.consultado(t))]


def consulta_pendentes(d, tabelas, rede, grava, emite=print, parada=True,
                       congelamento=True, excecoes=None, pular=frozenset(), ao_falhar=None):
    """Consulta, um termo por vez, as tabelas pendentes, atualizando-as no lugar, e chama
    `grava()` a cada GRAVA_A_CADA termos e ao fim. Devolve as tabelas consultadas. Na falha
    de fonte externa, chama `ao_falhar(termo, restantes, erro, histórico)` quando dado,
    grava o que já foi consultado e levanta FonteExterna; o termo interrompido fica
    aguardando consulta, sem resultado parcial."""
    lista = [t for t in pendentes(d, tabelas, congelamento) if R.chave_de(t) not in pular]
    feitas = []
    for k, t in enumerate(lista):
        try:
            campos = consulta_termo(t["termo_informado"], automaticos(d, t["faceta"], t["idioma"]),
                                    rede, parada, idioma=t["idioma"], excecoes=excecoes)
        except FonteExterna as e:
            if ao_falhar is not None:
                ao_falhar(t, lista[k + 1:], e, list(getattr(rede, "feitas", [])))
            grava()
            raise FonteExterna(
                f"termo {t['termo_informado']!r} ({t['faceta']}, {t['idioma']}): {e}. Validação "
                f"interrompida sem nova tentativa; {len(feitas)} termo(s) consultado(s) e "
                f"gravado(s) nesta execução, {len(lista) - k} sem consulta (inclusive este, "
                f"que fica aguardando consulta).") from None
        for c in R.CAMPOS_SCRIPT:
            t.pop(c, None)
        t.update({c: v for c, v in campos.items() if v})
        t["consultado_em"] = agora()
        t["origem_da_consulta"] = R.ORIGEM_AUTOMATICA
        R.atualiza(t, excecoes)
        if R.sem_sugestoes(t) and not R.decidido(t):
            # Decisão do pesquisador: termo consultado sem sugestão recebe `aceite_ReT = true`.
            t["aceite_ReT"] = True
        feitas.append(t)
        rec = t.get("classificacao_recomendada")
        rec = rec if rec in R.RECOMENDACOES else None
        emite(f"[{len(feitas):>3}] {t['faceta']} {t['idioma']} {t['termo_informado'][:44]!r}: "
              + (f"{rec}: {t['termos_localizados'][0]}" if rec
                 else "sem sugestões (aceite true)" if R.sem_sugestoes(t)
                 else f"sem recomendação, {len(t['termos_localizados'])} termo(s) "
                      f"sugerido(s)"))
        if len(feitas) % GRAVA_A_CADA == 0:
            grava()
    grava()
    return feitas


# --------------------------------------------------------------- fase 1: consistência
def consistencia(ctx, d):
    """Problemas da fase 1: as regras de `protocolo validar --termos` sobre o quadro e o registro
    (`consistencia.problemas_classificacao`) e a atribuição única do quadro."""
    from ..geracao import problemas_atribuicao                      # noqa: PLC0415
    return Resultado(list(C.problemas_classificacao(ctx, d)) +
                     [Problema(x, tipo=A.ATRIBUICAO_UNICA)
                      for x in problemas_atribuicao(d)])


# --------------------------------------------------------------- etapa 1: a trava
COMPLETUDE_POR_CELULA = ("A completude de idiomas é conferida por célula: não pareia termos, "
                         "e a célula preenchida não garante a versão de cada termo nativo.")


def celulas_pendentes(d):
    """[(faceta, linha interna, idioma)] das células vazias de idioma que não é o nativo, numa
    linha cuja célula nativa tem termo, nas três linhas. A célula com termo, ou com o
    marcador "sem equivalente", não é pendência."""
    nativa = lingua_nativa(d["idiomas"])
    saida = []
    for f in d["tabelas"]:
        for c in LINHAS:
            if not f["linhas"][nativa][c]:
                continue
            for i in d["idiomas"]:
                if i != nativa and not f["linhas"][i][c] and c not in f["sem_equivalente"][i]:
                    saida.append((f, c, i))
    return saida


def descreve_celula(f, c, idioma, nativa):
    rotulo = next(r.texto for r in LINHAS_CT if r.interno == c)
    return (f"{f['ct']} ({f['id']}), {rotulo!r}, {idioma}: vazia, com termo em {nativa} — "
            f"incluir a versão ou, por decisão do ReT, pôr o marcador "
            f"`{SEM_EQUIVALENTE}` ou `-` (sem equivalente)")


def consistencia_do_quadro(d):
    """A reprovação da consistência que depende só do quadro: termo repetido na célula, termo
    em mais de uma linha do QT, a mesma forma em mais de uma ocorrência do QT (duplicata) e
    violação da atribuição única. É a parte que a edição do quadro resolve, e a que
    `termos validar --gravar` exige sem duplicata. A trava da etapa 2 é mais ampla
    (`pendencias12`): além desta, a célula pendente de idioma, a proposta de padronização sem
    recusa e a dessincronia do registro."""
    from ..geracao import problemas_atribuicao                      # noqa: PLC0415
    return Resultado(list(C.problemas_repeticao(d)) + list(C.problemas_duplicata(d)) +
                     [Problema(x, tipo=A.ATRIBUICAO_UNICA)
                      for x in problemas_atribuicao(d)])


def etapa1(ctx, d):
    """(reprovação da consistência do quadro, células pendentes de idioma): a parte da
    pendência que a edição do quadro e a sincronia da etapa 1 resolvem."""
    return consistencia_do_quadro(d), celulas_pendentes(d)


def pendencias12(ctx, d, tabelas=None):
    """A árvore das ocorrências dos Blocos 1 e 2 da listagem (`Arvore`), a única fonte da
    trava: o que a listagem mostra nesses blocos é o que impede a etapa 2."""
    from ..erros import DadosInvalidos                              # noqa: PLC0415
    if tabelas is None:
        try:
            lidas = R.le(ctx.texto_validacao, ctx.caminhos_termos)
        except DadosInvalidos:
            lidas = []
        tabelas = R.sincroniza(d, lidas, excecoes=_excecoes(ctx))
    arv = Arvore(d)
    _fases12(ctx, d, tabelas, arv)
    return arv


def trava_global(arv):
    """Se a árvore dos Blocos 1 e 2 tem ocorrência que trava toda a busca: a do nível geral
    (não localizada num QT), a do Bloco 1.1 (consistência estrutural) e a do Bloco 2
    (dessincronia)."""
    return bool(arv.geral) or any(x[0] in TRAVA_GLOBAL for x in arv.itens)


def termos_pulados(d, arv):
    """{chave do registro} dos termos que o `termos buscar --gravar` pula: o termo de cada
    ocorrência dos Blocos 1.2 a 1.4 e, na célula pendente, os termos nativos da linha. A
    ocorrência no nível do QT (forma entre idiomas) não pula termo."""
    nativa = lingua_nativa(d["idiomas"])
    por_id = {f["id"]: f for f in d["tabelas"]}
    saida = set()
    for fase, fid, no, _ in arv.itens:
        if fase in TRAVA_GLOBAL or fase == "3" or no is None:
            continue
        if no[0] == "linha":
            saida |= {R.chave(fid, nativa, t) for t in por_id[fid]["linhas"][nativa][no[1]]}
        else:
            saida.add((str(fid), no[2], no[1]))
    return saida


def etapa1_bloqueia(ctx, d, tabelas=None):
    """Se os Blocos 1 e 2 têm ocorrência que trava toda a busca (`trava_global`). Nomeada para
    que o autoteste a troque e prove que o caso falharia com a trava desligada."""
    return trava_global(pendencias12(ctx, d, tabelas))


# --------------------------------------------------------------- fase 6: listagem
CMD_SINCRONIZA = "python3 -m rsl termos validar --gravar"
CMD_BUSCA = "python3 -m rsl termos buscar --gravar"
CMD_SUGERE = "python3 -m rsl termos sugerir"
CMD_STR = "python3 -m rsl expressoes gerar"
CMD_PADRONIZA = "termos padronizar --gravar"   # como a padronização o escreve


def acoes(d, tabelas):
    """[texto] das ações sobre o quadro: as que o `--gravar` aplica e, com o motivo, as que
    ficam para decidir à mão (`quadro.planeja`)."""
    plano = Q.planeja(d, tabelas)
    return plano.aplicaveis + plano.a_decidir


def _primeiro(t):
    """O primeiro dos termos recomendados e quantos outros ficam no registro."""
    itens = t.get("termos_localizados") or []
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


def secao_excluidos(d, emite=print):
    """Seção dos termos excluídos da seção `[excluidos]` do controle terminológico, à parte
    da listagem: por idioma, sem estado de consulta (fora da consulta e da padronização)."""
    excluidos = d.get("excluidos") or {}
    if not any(excluidos.get(i) for i in d["idiomas"]):
        return
    emite("\nTERMOS EXCLUÍDOS (fora da consulta e da padronização, por idioma):")
    for i in d["idiomas"]:
        termos = excluidos.get(i) or []
        if termos:
            emite(f"  {i}: {', '.join(repr(t) for t in termos)}")


def rotulo_da_linha(c):
    return next(r.texto for r in LINHAS_CT if r.interno == c)


def no_da_linha(f, c, nativa):
    """O nó da árvore de uma célula pendente: a linha, com os termos nativos dela."""
    return ("linha", c, f"linha {rotulo_da_linha(c)!r} (termos em {nativa}: "
                        f"{', '.join(f['linhas'][nativa][c])})")


def _excecoes(ctx):
    """As exceções de flexão que o controle terminológico usa: nenhuma. O arquivo de flexões
    serve só à geração das expressões de busca por base; no quadro, todo termo flexionado
    pelas regras é apontado, com exceção declarada ou não, e cabe ao ReT ignorar a proposta ou
    recusá-la no registro (decisão do pesquisador, 2026-12-07). Ponto único, para que nenhuma
    fase do controle volte a consultar o arquivo."""
    return {}


def sugestoes_do_registro(d, lidas, f, idioma):
    """[texto] das sugestões, para uma célula pendente de `idioma` no QT `f`, tiradas do
    registro em disco: as tabelas da mesma faceta e idioma sem termo no quadro (já
    consultadas ou não), na forma em caixa baixa. Não se inventa termo: sem tabela assim, não
    há sugestão do registro."""
    from .padronizacao import caixa_baixa                           # noqa: PLC0415
    no_q = {R.chave(*k) for k in R.termos_do_quadro(d)}
    saida = []
    for t in lidas:
        if t["faceta"] != f["id"] or t["idioma"] != idioma or R.chave_de(t) in no_q:
            continue
        forma = caixa_baixa(t["termo_informado"])
        if R.consultado(t):
            rec = t.get("classificacao_recomendada")
            linha = LINHA_SUGERIDA.get(rec or "")
            info = (f"consultado: {rec} {_primeiro(t)}, linha sugerida {linha!r}" if linha
                    else "consultado, sem recomendação (nenhuma linha sugerida)")
        else:
            info = "sem consulta"
        saida.append(f"sugestão (registro): {forma!r} — {info}; a tabela sai do registro no "
                     f"próximo `{CMD_SINCRONIZA}`: incluir o termo no quadro antes, se for "
                     f"adotado, para não perder a consulta")
    return saida


def _variante(d, t, excecoes):
    """O termo do quadro (mesma faceta e idioma) de que a tabela órfã é variante de caixa ou
    de número, ou None."""
    from .padronizacao import singular as _sing                     # noqa: PLC0415
    f = next((x for x in d["tabelas"] if x["id"] == t["faceta"]), None)
    if f is None or t["idioma"] not in f["termos"]:
        return None
    base = normaliza_termo(_sing(t["termo_informado"], t["idioma"], excecoes) or t["termo_informado"])
    return next((x for x in f["termos"][t["idioma"]] if normaliza_termo(x) == base), None)


def _sem_sincronia(texto):
    return texto.startswith("registro da validação dessincronizado")


def _localiza(d, texto):
    """(faceta, termo, idioma) de um problema da consistência, lidos do texto: a primeira
    faceta (FCTn) ou QT citado, o idioma que a segue e o primeiro termo entre aspas. O que não
    se localiza fica no nível geral."""
    import re                                                       # noqa: PLC0415
    ids = {f["id"]: f for f in d["tabelas"]}
    cts = {f["ct"]: f for f in d["tabelas"]}
    fid = idioma = None
    m = re.search(r"\b(FCT\d+|QT\d+)\b(?:[ ,]+(\w{2})\b)?", texto)
    if m:
        f = ids.get(m.group(1)) or cts.get(m.group(1))
        fid = f["id"] if f else None
        idioma = m.group(2) if m.group(2) in d["idiomas"] else None
    t = re.search(r"'([^']+)'", texto)
    return fid, (t.group(1) if t else None), idioma


FASES = {
    "1.1": "Bloco 1.1 — consistência do quadro: duplicados, repetição, linha e atribuição "
           "única (trava toda a busca)",
    "1.2": "Bloco 1.2 — completude de idiomas: célula pendente (a busca pula os termos "
           "nativos da linha)",
    "1.3": "Bloco 1.3 — singular e plural (a busca pula o termo)",
    "1.4": "Bloco 1.4 — caixa, hífen e forma entre idiomas (a busca pula o termo)",
    "2": "Bloco 2 — sincronia do registro: registro dessincronizado (trava toda a busca)",
    "3": "Bloco 3 — validação nos instrumentos (consulta, aceites e ações sobre o quadro)"}
# Os subblocos que travam o `termos buscar --gravar` inteiro; os demais dos Blocos 1 e 2
# pulam só os termos da ocorrência (`termos_pulados`).
TRAVA_GLOBAL = ("1.1", "2")
SUBBLOCO_DA_PROPOSTA = {"número": "1.3", "caixa": "1.4", "hífen": "1.4",
                        "forma entre idiomas": "1.4"}


class Arvore:
    """As ocorrências da listagem, por bloco de verificação (`FASES`), QT e termo, cada uma
    com a sugestão. O nó do termo é a forma normalizada e o idioma ("'tesauro' (pt)"); o nó
    de uma célula pendente é a linha e o idioma. Ocorrência sem QT fica no nível geral, antes
    das fases. A fase das ocorrências seguintes é `self.fase`."""

    def __init__(self, d):
        self.d = d
        self.geral = []
        self.itens = []                 # (fase, faceta, nó, texto)
        self.formas = {}                # forma normalizada -> a primeira grafia vista
        self.fase = "1.1"

    def poe(self, fid, termo, idioma, texto):
        if fid is None:
            self.geral.append(texto if termo is None else f"{termo!r}: {texto}")
            return
        if termo is None:
            no = None
        elif isinstance(termo, tuple):
            no = ("linha", termo[1], idioma, termo[2])
        else:
            no = ("termo", normaliza_termo(termo), idioma)
            self.formas.setdefault((no[1], idioma), termo)
        self.itens.append((self.fase, fid, no, texto))

    def __bool__(self):
        return bool(self.geral or self.itens)

    def _rotulo(self, no, forma):
        if no[0] == "linha":
            return f"{no[3]}, {no[2]}"
        t = forma.get((no[1], no[2]), self.formas.get((no[1], no[2])))
        return f"{t!r} ({no[2]})" if no[2] else repr(t)

    def imprime(self, emite, fases=None):
        """`fases`: só esses blocos (todos, sem ela)."""
        d = self.d
        if self.geral:
            emite("\nGeral:")
            for x in self.geral:
                emite(f"  - {x}")
        ordem_idioma = {i: n for n, i in enumerate(d["idiomas"])}
        for fase, titulo in FASES.items():
            if fases is not None and fase not in fases:
                continue
            da_fase = [x for x in self.itens if x[0] == fase]
            if not da_fase:
                detalhe(f"\n{titulo} — sem ocorrências", emite=emite)
                continue
            emite(f"\n{titulo}")
            facetas = [(f["id"], f["ct"], f) for f in d["tabelas"]]
            vistas = {x[0] for x in facetas}
            for x in da_fase:
                if x[1] not in vistas:
                    vistas.add(x[1])
                    facetas.append((x[1], x[1], None))
            for fid, ct, f in facetas:
                meus = [x for x in da_fase if x[1] == fid]
                if not meus:
                    continue
                pos, forma = {}, {}
                if f is not None:
                    for i in d["idiomas"]:
                        for c in LINHAS:
                            for t in f["linhas"][i][c]:
                                pos.setdefault(normaliza_termo(t), len(pos))
                                forma.setdefault((normaliza_termo(t), i), t)
                nos = []
                for x in meus:
                    if x[2] not in nos:
                        nos.append(x[2])

                def chave(no):
                    if no is None:
                        return (0, 0, 0)
                    ling = ordem_idioma.get(no[2], 99)
                    if no[0] == "linha":
                        return (3, LINHAS.index(no[1]), ling)
                    return (1, pos[no[1]], ling) if no[1] in pos else (2, 0, ling)
                emite(f"  {ct} ({fid})")
                for no in sorted(nos, key=chave):
                    textos = [x[3] for x in meus if x[2] == no]
                    if no is None:
                        for texto in textos:
                            emite(f"    - {texto}")
                        continue
                    emite(f"    {self._rotulo(no, forma)}")
                    for texto in textos:
                        emite(f"      - {texto}")


def secao_strs(d, excecoes, emite=print, regravadas=None):
    """A seção das STRs, depois dos blocos: a diferença entre a STR do protocolo e a gerada
    do quadro, por faceta. É só relato — não cria `Problema`, não muda o código de saída e
    não grava; recomenda `expressoes gerar` para o detalhe, e a correção normal é o `--gravar`
    deste comando. `regravadas`: quantas STRs o `--gravar` regravou nesta execução."""
    from ..geracao import descreve, diferencas                     # noqa: PLC0415
    # A STRX pertence à seção [excluidos], não ao quadro; a listagem do termo excluído fica
    # só na seção própria, e a conferência da STRX é de `expressoes gerar`/`protocolo validar`.
    difs = {fid: dif for fid, dif in diferencas(d, excecoes).items()
            if fid != FACETA_EXCLUIDOS}
    feito = f"{regravadas} regravada(s) nesta execução; " if regravadas else ""
    cab = (f"\nSTRs (relato; não reprova e não grava) — {feito}diferença entre a STR do "
           f"protocolo e a gerada do quadro:")
    if not difs:
        detalhe(cab, "  nenhuma diferença: as STRs do protocolo são as geradas do quadro.",
                emite=emite)
        return
    emite(cab)
    for fid in sorted(difs):
        for linha in descreve(fid, difs[fid], d):
            emite(f"  {linha}")
    emite(f"  detalhe e reparo manual: `{CMD_STR}`; a correção normal é "
          f"`{CMD_SINCRONIZA}`.")


def _sugestao_do_problema(texto):
    """O comando que corrige a reprovação de `protocolo validar`: a padronização para
    repetição, duplicata e forma base/caixa; o quadro para a atribuição única; o quadro ou o
    registro, por decisão do ReT, para a classificação."""
    if "repetido na linha" in texto or "duplicata no QT" in texto:
        return "corrigir com `termos padronizar --gravar`"
    if "consta do quadro de" in texto:
        return "editar o quadro (atribuição única)"
    return "corrigir no quadro ou no registro (decisão do ReT; detalhe em `protocolo validar`)"


def _fases12(ctx, d, tabelas, arv):
    """Popula os Blocos 1 e 2 da `arv` e devolve (problemas, do_quadro, celulas, lidas,
    recusadas): a fonte única da listagem e da trava."""
    from ..erros import DadosInvalidos                              # noqa: PLC0415
    from .padronizacao import achados_e_recusadas                   # noqa: PLC0415
    caminho = relativo(ctx.config.caminho("protocolo.termos"))
    excecoes = _excecoes(ctx)
    nativa = lingua_nativa(d["idiomas"])

    problemas = consistencia(ctx, d)
    do_quadro, celulas = etapa1(ctx, d)
    for p in problemas:
        texto = str(p)
        if _sem_sincronia(texto):
            continue
        fid, termo, idioma = _localiza(d, texto)
        arv.poe(fid, termo, idioma, f"reprova (`protocolo validar --termos`): {texto} — "
                                    f"{_sugestao_do_problema(texto)}")
    try:
        lidas = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    except DadosInvalidos:
        lidas = []
    arv.fase = "2"
    ausentes, excedentes = (R.diferenca(d, lidas) if ctx.texto_validacao is not None
                            else ([], []))
    sem_tabela = {R.chave(*x) for x in ausentes}
    sugeridas = {(f["id"], i) for f, _, i in celulas}
    if ctx.texto_validacao is not None:
        for fid, idioma, t in ausentes:
            arv.poe(fid, t, idioma,
                    f"termo ausente do registro — sugestão: "
                    f"`{CMD_SINCRONIZA}` inclui a tabela, sem busca; depois, `{CMD_BUSCA}` "
                    f"faz a busca efetiva")
        por = R.por_chave(lidas)
        for fid, idioma, t in excedentes:
            tab = por.get(R.chave(fid, idioma, t), {"faceta": fid, "idioma": idioma,
                                                    "termo_informado": t})
            var = _variante(d, tab, excecoes)
            nota = (f"; é variante de {var!r}, que está no quadro (a consulta de {t!r} não "
                    f"vale para {var!r})" if var else "")
            if not var and (fid, idioma) in sugeridas:
                nota = f"; sugerida para a célula vazia em {idioma} (ver a linha, abaixo)"
            arv.poe(fid, t, idioma,
                    f"tabela sem termo no quadro{nota} — sugestão: "
                    f"`{CMD_SINCRONIZA}` a retira, sem busca")

    arv.fase = "1.2"
    for f, c, i in celulas:
        sug = sugestoes_do_registro(d, lidas, f, i)
        texto = (f"célula vazia, com termo em {nativa} — incluir a versão ou, por decisão do "
                 f"ReT, pôr o marcador `{SEM_EQUIVALENTE}` ou `-` (sem equivalente); a etapa 2 "
                 f"(`{CMD_BUSCA}`) pula os termos nativos da linha enquanto ela estiver vazia; "
                 f"versão por `termos validar --versao`, candidatos por `{CMD_SUGERE}`")
        arv.poe(f["id"], no_da_linha(f, c, nativa), i, texto)
        for x in sug:
            arv.poe(f["id"], no_da_linha(f, c, nativa), i, x)
        arv.poe(f["id"], no_da_linha(f, c, nativa), i,
                f"candidatos dos instrumentos, sem gravar: `{CMD_SUGERE}`")

    propostas, recusadas = achados_e_recusadas(d, excecoes, tabelas)
    # A troca que `termos padronizar` não aplica (forma já no QT ou em outra faceta) fica a
    # decidir à mão: a listagem não a manda ao comando que não a resolve.
    decidir = {(fid, i, t): texto.split(": ")[-1].replace("; decidir à mão", "")
               for fid, i, t, texto in P.plano(d, tabelas, excecoes).por_termo
               if texto.endswith("decidir à mão")}
    for x in propostas:
        texto = x["texto"]
        motivo = decidir.get((x["fid"], x["idioma"], x["termo"]))
        if motivo and CMD_PADRONIZA in texto:
            texto = texto.replace(f"corrigir com `{CMD_PADRONIZA}`",
                                  f"fica a decidir à mão no quadro ({motivo}; `termos "
                                  f"padronizar` não a aplica)")
        arv.fase = SUBBLOCO_DA_PROPOSTA.get(texto.split(" —")[0], "1.4")
        arv.poe(x["fid"], x["termo"], x["idioma"], texto)
    return problemas, do_quadro, celulas, lidas, recusadas, sem_tabela


def listagem(ctx, d, tabelas, emite=print, gravou=False, fase3=None, aplicadas=None,
             travado=False, comando="validar", regravadas=None):
    """Imprime só as pendências, por bloco, QT e termo (`Arvore`), e devolve o código da
    fase 1. `aplicadas`: com `--gravar`, (ações aplicadas ao quadro, motivo da recusa da
    gravação do protocolo ou None). `travado`: o `termos buscar --gravar` parou na etapa 1.
    `fase3`: [(faceta, nó, idioma, texto)] dos candidatos em outros idiomas da execução.
    `regravadas`: com `--gravar`, quantas STRs foram regravadas."""
    caminho = relativo(ctx.config.caminho("protocolo.termos"))
    normais = [t for t in tabelas if t["faceta"] != FACETA_EXCLUIDOS]
    aguardando = pendentes(d, tabelas)
    sem_aceite = [t for t in normais if R.consultado(t) and not R.decidido(t)
                  and not D.so_sugestoes(t)]
    arv = Arvore(d)
    excecoes = _excecoes(ctx)
    nativa = lingua_nativa(d["idiomas"])
    problemas, do_quadro, celulas, lidas, recusadas, sem_tabela = _fases12(
        ctx, d, tabelas, arv)
    feito = (" (gravado nesta execução" + (", com busca)." if comando == "buscar"
                                           else ", sem busca).") if gravou
             else " (nada gravado; nenhuma requisição).")
    detalhe(f"arquivo de termos: {caminho}", emite=emite)
    resumo = (f"{len(normais)} termo(s), {len(aguardando)} aguardando consulta, "
              f"{len(sem_aceite)} sem aceite"
              + (f", {recusadas} proposta(s) de padronização recusada(s) pelo ReT"
                 if recusadas else ""))
    emite(f"CONTROLE TERMINOLÓGICO — {resumo}"
          + (feito if gravou else " (nada gravado; nenhuma requisição)."))
    registra_resumo((f"gravado: {resumo}" if gravou else f"conferido: {resumo}")
                    + (f"; {regravadas} STR(s) regravada(s)" if regravadas else "")
                    + ("" if gravou else "; nada foi gravado"))
    emite(COMPLETUDE_POR_CELULA)
    emite("Ocorrências por bloco de verificação, QT e termo, cada uma com a sugestão.")
    arv.fase = "3"
    arq_termos = relativo(ctx.config.caminho("protocolo.termos"))
    for t in sem_aceite:
        arv.poe(t["faceta"], t["termo_informado"], t["idioma"],
                f"aceite a dar (`aceite_ReT = true` ou `false` na tabela do termo em "
                f"{arq_termos}): "
                + (f"{t['classificacao_recomendada']} — "
                   if t.get("classificacao_recomendada") in R.RECOMENDACOES
                   else "sem recomendação — ") + _primeiro(t))
    for t in aguardando:
        if R.chave_de(t) in sem_tabela:
            continue                    # a ocorrência da dessincronia já traz os dois passos
        arv.poe(t["faceta"], t["termo_informado"], t["idioma"],
                "aguardando consulta em " + ", ".join(
                    i["sigla"] for i in automaticos(d, t["faceta"], t["idioma"]))
                + f" — sugestão: `{CMD_BUSCA}`")
    for t in normais:
        if R.origem(t) == R.ORIGEM_MANUAL:
            arv.poe(t["faceta"], t["termo_informado"], t["idioma"],
                    f"consulta manual (`origem_da_consulta = \"manual\"`, em "
                    f"{t.get('consultado_em')}): os campos do script foram preenchidos pelo "
                    f"pesquisador, não pela consulta automática")
    for t in normais:
        if not R.decidido(t):
            for m in manuais(d, t["faceta"], t["idioma"]):
                arv.poe(t["faceta"], t["termo_informado"], t["idioma"],
                        f"validação manual: {STATUS_MANUAL} em {m['sigla']}")
    for t in normais:
        if not R.consultado(t):
            continue
        planejados = {i["sigla"] for i in automaticos(d, t["faceta"], t["idioma"])}
        fora = sorted(R.siglas(t) - planejados)
        if fora:
            arv.poe(t["faceta"], t["termo_informado"], t["idioma"],
                    f"CONGELADO em instrumento que já não é planejado ({', '.join(fora)}); "
                    f"reconsultar apagando os campos do script")
    if not gravou:
        for t in normais:
            if no_mesmo_ct(d, t, t.get("termo_recomendado") or ""):
                continue
            if (a := R.adota(dict(t), excecoes=excecoes)):
                arv.poe(t["faceta"], t["termo_informado"], t["idioma"],
                        f"termo a adotar no próximo `--gravar` (aceite true, termo recomendado "
                        f"calculado, termo adotado vazio) → {a!r}")
    plano = Q.planeja(d, tabelas, excecoes)
    aplicaveis = set(plano.aplicaveis)
    if aplicadas is not None:
        feitas, recusa = aplicadas
        for x in feitas:
            arv.poe(None, None, None, f"aplicado ao quadro do protocolo nesta execução: {x}")
        if recusa:
            arv.poe(None, None, None, f"protocolo não gravado: {recusa}")
    for fid, idioma, termo, texto in plano.por_termo:
        if texto in aplicaveis:
            prefixo = ("ação não aplicada" if aplicadas is not None
                       else "o próximo `--gravar` aplica ao quadro")
        elif texto in plano.dispensadas:
            prefixo = "ação dispensada"
        else:
            prefixo = "a decidir à mão no quadro"
        arv.poe(fid, termo, idioma, f"{prefixo}: {texto}")

    for fid, no, idioma, texto in fase3 or []:
        arv.poe(fid, no, idioma, texto)

    if travado:
        if do_quadro:
            arv.poe(None, None, None,
                    f"a consistência do quadro reprova ({len(do_quadro)} problema(s), de "
                    f"repetição, de duplicata ou de atribuição única): pendência da etapa 1")
        arv.poe(None, None, None,
                "etapa 2 não executada: o `--gravar` aguarda a decisão do ReT sobre as "
                "pendências da etapa 1. Nenhuma requisição foi feita, e nada foi gravado")
    if not C.validacao_completa(d, tabelas):
        n = len(C.divergencias_estritas(d, tabelas))
        if n:
            arv.poe(None, None, None,
                    f"{n} divergência(s) da linha \"Descritores correspondentes\" só "
                    f"relatada(s) até todo termo ter aceite (detalhe em `documentos "
                    f"validar`)")
    if arv:
        arv.imprime(emite)
    else:
        emite("Nada pendente.")
    secao_excluidos(d, emite)
    secao_strs(d, le_excecoes(ctx), emite, regravadas)
    secao_classificacao(ctx, d, emite)
    A.registra_acoes(problemas, ctx.config)
    return problemas.codigo


def secao_classificacao(ctx, d, emite=print, relata=None):
    """Relato da classificação, depois dos blocos de verificação: as mesmas divergências que
    `protocolo validar --termos` relata (`consistencia.relatos_classificacao`), sem reprovar e sem gravar. Sempre
    aparece; a vazia traz "— sem ocorrências". Não altera o "Nada pendente" dos blocos."""
    from ..achados import imprime_orientacao                        # noqa: PLC0415
    relatos = (relata or C.relatos_classificacao)(ctx, d)
    if not relatos:
        detalhe("RELATO DA CLASSIFICAÇÃO (não reprova): — sem ocorrências", emite=emite)
        return
    emite("RELATO DA CLASSIFICAÇÃO (não reprova):")
    for x in relatos:
        emite(f"  - {x}")
    imprime_orientacao(relatos, ctx.config, emite)


# --------------------------------------------------------- gravação no protocolo
def edita_protocolo(ctx, d, tabelas, emite=print, incluir=()):
    """Aplica ao protocolo as ações do plano e regenera as STRs divergentes. Devolve
    (contexto, d, tabelas, aplicadas, recusa, regravadas): sem gravação, os de entrada, o
    motivo da recusa (ou None) e 0. `regravadas` é o número de STRs que o `--gravar`
    regravou nesta execução; a regeneração não altera o quadro. `incluir`: (faceta, idioma,
    linha, termo) dos candidatos das células pendentes."""
    from ..geracao import (diferencas, problemas_atribuicao,  # noqa: PLC0415
                           regrava_toml)
    plano = Q.planeja(d, tabelas, _excecoes(ctx), incluir)
    arquivos = ctx.arquivos_do_protocolo
    try:
        quadro = Q.toml_com(arquivos["controle_terminologico"], d, plano.linhas) \
            if plano.muda else arquivos["controle_terminologico"]
        d2 = ctx.com_arquivo("controle_terminologico", quadro).protocolo()
    except (ValueError, ProtocoloInvalido) as e:
        return ctx, d, tabelas, [], f"o quadro editado não se relê ({e}); nada foi gravado.", 0
    if plano.muda:
        relido = {f["id"]: f["linhas"] for f in d2["tabelas"]}
        if relido != plano.linhas:
            return ctx, d, tabelas, [], ("o quadro relido difere do planejado; nada foi "
                                         "gravado no protocolo."), 0
    if problemas_atribuicao(d2):
        return ctx, d, tabelas, [], ("o quadro editado violaria a atribuição única; nada foi "
                                     "gravado no protocolo."), 0
    # A STR regravada usa as contagens que a adoção transferiu ao termo novo (por construção:
    # as do registro sincronizado com o quadro editado, não as do arquivo lido antes).
    tabelas2 = R.sincroniza(d2, plano.tabelas, excecoes=_excecoes(ctx))
    excecoes_str = le_excecoes(R.ctx_com_termos_gravados(ctx, tabelas2))
    difs = {fid: dif for fid, dif in diferencas(d2, excecoes_str).items()
            if not (fid == FACETA_EXCLUIDOS and dif.get("indecidiveis"))}
    if not plano.muda and not difs:
        return ctx, d, tabelas, [], None, 0
    try:
        strings = regrava_toml(arquivos["expressoes"], d2, excecoes_str)
    except ProtocoloInvalido as e:
        return ctx, d, tabelas, [], f"as STRs não se regeneram ({e}); nada foi gravado.", 0
    novos = {"controle_terminologico": quadro, "expressoes": strings}
    recusa = _grava_arquivos(ctx, novos)
    if recusa:
        return ctx, d, tabelas, [], recusa, 0
    ctx2 = ctx.com_arquivo("controle_terminologico", quadro).com_arquivo("expressoes", strings)
    d2 = ctx2.protocolo()
    return ctx2, d2, tabelas2, plano.aplicaveis, None, len(difs)


def _grava_arquivos(ctx, novos):
    """Grava os arquivos de `[protocolo]` de `novos` ({chave: texto}) que mudaram, pelo
    `Contexto` (design D3): `ctx.grava_varios` confere cada um contra o que a execução leu
    antes de gravar qualquer um — o arquivo que mudou depois da leitura recusa a gravação
    inteira, tudo ou nada. Devolve o motivo da recusa, ou None."""
    mudaram = {("protocolo", chave): texto for chave, texto in novos.items()
               if texto != ctx.arquivos_do_protocolo[chave]}
    if not mudaram:
        return None
    try:
        ctx.grava_varios(mudaram)
    except FonteMudou:
        return ("o protocolo mudou durante a execução; nada foi gravado nele. Rodar "
                "`--gravar` de novo.")
    return None


# ---------------------------------------------------- aplicação da padronização
def _imprime_plano_padronizacao(plano, emite, gravou=False):
    """As trocas e retiradas do plano de padronização, aplicadas ou a aplicar, e as que ficam
    a decidir à mão."""
    if plano.aplicaveis:
        emite("\nTrocas e retiradas " + ("aplicadas ao quadro" if gravou
                                         else "que seriam aplicadas ao quadro") + ":")
        for x in plano.aplicaveis:
            emite(f"  - {x}")
    if plano.a_decidir:
        emite("\nTrocas que ficam a decidir à mão (não aplicadas):")
        for x in plano.a_decidir:
            emite(f"  - {x}")
    if not plano.aplicaveis and not plano.a_decidir:
        detalhe("\nNenhuma troca nem retirada a aplicar.", emite=emite)


def _grava_quadro_padronizado(ctx, d, linhas, tabelas, excecoes):
    """Aplica ao protocolo as `linhas` do plano de padronização, relê, regenera as STRs
    divergentes e sincroniza o registro com o quadro, sem adotar termo nem gravar aceite. A
    troca só de caixa conserva a tabela do termo (a chave é normalizada); a de número põe a
    forma base aguardando consulta. Devolve (contexto, d, tabelas, recusa, regravadas)."""
    from ..geracao import (diferencas, problemas_atribuicao,  # noqa: PLC0415
                           regrava_toml)
    arquivos = ctx.arquivos_do_protocolo
    try:
        quadro = Q.toml_com(arquivos["controle_terminologico"], d, linhas)
        d2 = ctx.com_arquivo("controle_terminologico", quadro).protocolo()
    except (ValueError, ProtocoloInvalido) as e:
        return ctx, d, tabelas, f"o quadro editado não se relê ({e}); nada foi gravado.", 0
    if {f["id"]: f["linhas"] for f in d2["tabelas"]} != linhas:
        return ctx, d, tabelas, ("o quadro relido difere do planejado; nada foi gravado no "
                                 "protocolo."), 0
    if problemas_atribuicao(d2):
        return ctx, d, tabelas, ("o quadro editado violaria a atribuição única; nada foi "
                                 "gravado no protocolo."), 0
    difs = {fid: dif for fid, dif in diferencas(d2, le_excecoes(ctx)).items()
            if not (fid == FACETA_EXCLUIDOS and dif.get("indecidiveis"))}
    try:
        strings = regrava_toml(arquivos["expressoes"], d2, le_excecoes(ctx))
    except ProtocoloInvalido as e:
        return ctx, d, tabelas, f"as STRs não se regeneram ({e}); nada foi gravado.", 0
    recusa = _grava_arquivos(ctx, {"controle_terminologico": quadro, "expressoes": strings})
    if recusa:
        return ctx, d, tabelas, recusa, 0
    ctx2 = ctx.com_arquivo("controle_terminologico", quadro).com_arquivo("expressoes", strings)
    d2 = ctx2.protocolo()
    tabelas2 = R.sincroniza(d2, tabelas, excecoes=excecoes, recalcula=False)
    return ctx2, d2, tabelas2, None, len(difs)


def cmd_padronizar(ctx, a, emite=print):
    """`termos padronizar [--gravar]`: aplica ao quadro o que o Bloco 1 tem de resposta única,
    sem rede — retira a repetição e a duplicata pela precedência e troca o termo pela forma
    base e pela caixa baixa, sem recusa e sem forma já no QT. Sem `--gravar`, só imprime as
    trocas e retiradas que faria e não altera arquivo. Com `--gravar`, edita o quadro, regenera
    as STRs divergentes e sincroniza o registro, sem adotar termo, gravar aceite nem consultar
    instrumento. Termina com a listagem de `termos validar`."""
    gravar = getattr(a, "gravar", False)
    d = ctx.protocolo()
    lidas = _le_registro(ctx)
    excecoes = _excecoes(ctx)
    tabelas = R.sincroniza(d, lidas, excecoes=excecoes)
    plano = P.plano(d, tabelas, excecoes)
    if not gravar:
        registra_resumo(f"conferido: padronização; {len(plano.aplicaveis)} troca(s) ou "
                        f"retirada(s) aplicável(is), {len(plano.a_decidir)} a decidir à mão; "
                        f"nada foi gravado")
        emite("PADRONIZAÇÃO — trocas e retiradas que seriam aplicadas ao quadro (nada "
              "gravado; nenhuma requisição).")
        _imprime_plano_padronizacao(plano, emite)
        return listagem(ctx, d, tabelas, emite, comando="padronizar")
    ctx2, d2, tabelas2, recusa, regravadas = _grava_quadro_padronizado(
        ctx, d, plano.linhas, tabelas, excecoes)
    if recusa is None:
        _relata_termos(emite, *R.grava(ctx2, tabelas2))
        _imprime_plano_padronizacao(plano, emite, gravou=True)
    codigo = listagem(ctx2.com_validacao(R.escreve(tabelas2)), d2, tabelas2, emite,
                      gravou=True, aplicadas=(plano.aplicaveis, recusa),
                      regravadas=regravadas, comando="padronizar")
    # A gravação recusada é REPROVADO: o `--gravar` não fez o que lhe foi pedido.
    if recusa:
        registra_resumo(f"gravação recusada: {recusa}")
        return reprova(f"corrigir a causa indicada na saída e repetir `python3 -m rsl "
                       f"termos padronizar --gravar`")
    registra_resumo(f"gravado: padronização aplicada ao quadro "
                    f"({len(plano.aplicaveis)} troca(s) ou retirada(s)); "
                    f"{regravadas} STR(s) regravada(s)")
    return codigo


# ------------------------------------------------- conferência efêmera da versão
LINHA_SUGERIDA = {R.REC_DESCRITOR: R_DESCRITORES.texto,
                  R.REC_SINONIMO: R_RELACIONADOS.texto}
SEM_LINHA = ("nenhuma linha é sugerida; a ausência de recomendação é da consulta, que é pela "
             "forma, e não do conceito")


def linha_sugerida(campos):
    """A linha que a recomendação sugere: a mesma regra da linha esperada. Sem recomendação,
    nenhuma, e nunca "Termo livre", que é linha do ReT."""
    return LINHA_SUGERIDA.get(campos.get("classificacao_recomendada") or "")


def argumentos_da_versao(d, a):
    """(faceta, idioma, termos) de `termos validar --versao`; Uso no argumento fora da forma."""
    fid, idioma = a.faceta, a.idioma
    termos = [x.strip() for x in (a.termo or [])]
    if not termos:
        raise Uso("`termos validar --versao FACETA IDIOMA TERMO...`: ao menos um termo é exigido")
    ids = [f["id"] for f in d["tabelas"]]
    if fid not in ids:
        raise Uso(f"`termos validar --versao`: faceta {fid!r} fora da tabela de facetas {ids}")
    nativa = lingua_nativa(d["idiomas"])
    if idioma not in d["idiomas"]:
        raise Uso(f"`termos validar --versao`: idioma {idioma!r} fora do cabeçalho do quadro "
                  f"{list(d['idiomas'])}")
    if idioma == nativa:
        raise Uso(f"`termos validar --versao`: {idioma!r} é a língua nativa; a versão é para os "
                  f"demais idiomas {[i for i in d['idiomas'] if i != nativa]}")
    if not all(termos):
        raise Uso("`termos validar --versao`: termo vazio")
    return fid, idioma, termos


def no_quadro(d, idioma, termo):
    """[(faceta, rótulo da linha)] em que a forma normalizada do termo já consta do quadro,
    no idioma."""
    alvo = normaliza_termo(termo)
    return [(f["id"], r.texto) for f in d["tabelas"] for r in LINHAS_CT
            if any(normaliza_termo(x) == alvo for x in f["linhas"][idioma][r.interno])]


def confere_versao(d, fid, idioma, termos, rede, emite=print, ctx=None):
    """Consulta cada candidato nos instrumentos `Automático` da faceta no idioma, com a
    precedência, a parada no primeiro descritor e a pré-checagem da busca, e imprime o
    instrumento, o termo encontrado e a linha sugerida. Não grava nada. FonteExterna sobe sem
    nova tentativa. Devolve OK."""
    insts = automaticos(d, fid, idioma)
    emite(f"CONFERÊNCIA DA VERSÃO — {fid}, {idioma}: {len(termos)} candidato(s) "
          f"(nada é gravado: nem o registro nem o protocolo).")
    if not insts:
        ms = [m["sigla"] for m in manuais(d, fid, idioma)]
        emite(f"{fid} não tem instrumento `Automático` em {idioma}: a validação é manual"
              + (f" ({STATUS_MANUAL} em {', '.join(ms)})" if ms else "")
              + "; nenhuma requisição feita e nenhuma linha sugerida.")
        return Saida.OK
    emite(f"Instrumentos, na ordem da tabela: {', '.join(i['sigla'] for i in insts)}.")
    excecoes = _excecoes(ctx)
    for termo in termos:
        campos = consulta_termo(termo, insts, rede, idioma=idioma, excecoes=excecoes)
        linha = linha_sugerida(campos)
        itens = campos.get("termos_localizados") or []
        emite(f"\n{termo!r}:")
        if linha:
            emite(f"  {campos['classificacao_recomendada']}: {itens[0]} — linha sugerida: {linha!r}")
            if len(itens) > 1:
                emite(f"  outros termos devolvidos (só informação): {', '.join(itens[1:])}")
        else:
            emite(f"  {SEM_LINHA}")
            if itens and itens != [R.SEM_SUGESTOES]:
                emite(f"  termos devolvidos, por prefixo ou sem a forma informada (só "
                      f"informação): {', '.join(itens)}")
            else:
                emite("  nenhum termo devolvido pelos instrumentos")
        for f_id, rot in no_quadro(d, idioma, termo):
            emite(f"  já consta do quadro: {f_id}, {idioma}, {rot!r}")
        base = singular(termo, idioma, excecoes)
        if base:
            emite(f"  {termo!r} é flexionado (plural): forma base recomendada {base!r}, que "
                  f"o quadro prioriza; o plural é derivado por base")
        baixa = caixa_baixa(base or termo)
        if baixa != (base or termo):
            emite(f"  forma em caixa baixa recomendada {baixa!r}: o quadro prioriza o "
                  f"registro em caixa baixa (conferir se é nome próprio)")
        if linha and caixa_baixa(R.rotulo(itens[0])) != R.rotulo(itens[0]):
            emite(f"  no quadro, o termo recomendado se registra em caixa baixa: "
                  f"{caixa_baixa(R.rotulo(itens[0]))!r}")
    return Saida.OK


# ----------------------------------------------------------------------- comando
def _rede(ctx):
    """A rede do TemaTres da integração, com a política de `[termos]`."""
    return ctx.integracoes.tematres.rede(ctx.config)


def _le_registro(ctx):
    """As tabelas do arquivo de termos (consulta e decisão), dos
    textos que o `ctx` leu (`ctx.texto_validacao`), que a conferência da gravação usa."""
    return R.le(ctx.texto_validacao, ctx.caminhos_termos)


def no_mesmo_ct(d, t, termo):
    """Se o termo recomendado `termo` (sem o instrumento) já consta do QT da tabela, no
    idioma dela, com forma diferente da do termo: adotá-lo duplicaria o termo."""
    rot = normaliza_termo(termo) if termo else ""
    if not rot or rot == normaliza_termo(t["termo_informado"]):
        return False
    f = next((x for x in d["tabelas"] if x["id"] == t["faceta"]), None)
    return bool(f) and any(normaliza_termo(x) == rot for x in f["termos"].get(t["idioma"], []))


def _so_duplicata(d):
    """A etapa 1 reprova só pelo que a retirada da duplicata resolve: repetição na célula,
    linha única e a própria duplicata. Simula a retirada (`quadro._retiradas`) e reconfere; se
    sobrar outra reprovação — a atribuição única, por exemplo —, a edição do protocolo continua
    bloqueada."""
    if not consistencia_do_quadro(d):
        return False
    import copy                                                      # noqa: PLC0415
    from . import quadro as Q                                       # noqa: PLC0415
    linhas = {f["id"]: copy.deepcopy(f["linhas"]) for f in d["tabelas"]}
    for f in d["tabelas"]:
        for _, (idioma, c, termo) in Q._retiradas(f, d["idiomas"]):
            if termo in linhas[f["id"]][idioma][c]:
                linhas[f["id"]][idioma][c].remove(termo)
    d2 = copy.deepcopy(d)
    for f in d2["tabelas"]:
        f["linhas"] = linhas[f["id"]]
    return not consistencia_do_quadro(d2)


def _relata_termos(emite, acrescentadas, retiradas):
    """Lista na saída o que a sincronização acrescentou ao arquivo de termos e o que retirou,
    com os campos da tabela retirada."""
    for faceta, idioma, termo in acrescentadas:
        emite(f"arquivo de termos: tabela acrescentada — {termo!r} ({faceta}, {idioma})")
    for t in retiradas:
        campos = {c: v for c, v in t.items() if c not in ("faceta", "idioma", "termo")}
        emite(f"arquivo de termos: tabela retirada — {t['termo']!r} ({t['faceta']}, "
              f"{t['idioma']})" + (f", com {campos}" if campos else ""))


def sincroniza_sem_busca(ctx, d, tabelas, emite=print, comando="validar",
                         fase3=None, incluir=()):
    """A gravação sem rede: adota o termo recomendado (aceite true, termo adotado vazio),
    grava o registro sincronizado com o quadro (inclui a tabela do termo novo, aguardando
    consulta, e retira a tabela sem termo no quadro), inclui os candidatos das células
    pendentes (`incluir`), retira as duplicatas, aplica ao quadro as ações do plano e regenera
    as STRs divergentes, mesmo sem ação no quadro. Com a consistência do quadro reprovada por
    outra causa que não a duplicata, o protocolo não é editado; a duplicata é removida mesmo
    com a etapa 1 reprovada por ela. Devolve o código da listagem, REPROVADO quando a gravação
    é recusada."""
    excecoes = _excecoes(ctx)
    for t in (x for x in tabelas if x["faceta"] != FACETA_EXCLUIDOS):
        if no_mesmo_ct(d, t, t.get("termo_recomendado") or ""):
            continue        # o recomendado já está no QT: adotá-lo duplicaria o termo
        if (a := R.adota(t, excecoes=excecoes)):
            emite(f"termo adotado (termo recomendado, aceite true): {R.nome(t)} → {a!r}")
    _relata_termos(emite, *R.grava(ctx, tabelas))
    problemas = consistencia_do_quadro(d)
    if problemas and not _so_duplicata(d):
        ctx2, d2, tabelas2, aplicadas, recusa = (
            ctx, d, tabelas, [], "a consistência do quadro reprova (repetição, duplicata ou "
                                 "atribuição única); o quadro não é editado até a correção "
                                 "pelo ReT.")
        regravadas = 0
    else:
        ctx2, d2, tabelas2, aplicadas, recusa, regravadas = edita_protocolo(
            ctx, d, tabelas, emite, incluir=incluir)
        if recusa is None and incluir:
            aplicadas = [f"incluir {termo!r} em {idioma} ({rotulo_da_linha(c)!r})"
                         for _fid, idioma, c, termo in incluir] + aplicadas
        if aplicadas:
            _relata_termos(emite, *R.grava(ctx2, tabelas2))
    codigo = listagem(ctx2.com_validacao(R.escreve(tabelas2)), d2, tabelas2, emite,
                      gravou=True, fase3=fase3, aplicadas=(aplicadas, recusa),
                      regravadas=regravadas, comando=comando)
    # A gravação recusada é REPROVADO: o `--gravar` não fez o que lhe foi pedido.
    if recusa:
        return reprova(f"corrigir a causa indicada na saída e repetir `{CMD_SINCRONIZA}`")
    return codigo


def _inclusoes(d, coletados):
    """[(faceta, idioma, linha, forma)] dos candidatos mais próximos que não recriam
    duplicata, uma inclusão por célula pendente. Sem candidato seguro, a célula continua
    pendente."""
    from .padronizacao import caixa_baixa as _baixa                  # noqa: PLC0415
    por_celula = {}
    for x in coletados:
        if x["cand"] is None or not x["termo"]:
            continue
        por_celula.setdefault((x["fid"], x["linha"], x["idioma"]), []).append(x)
    saida, adicionados = [], []
    for (fid, c, i), cands in por_celula.items():
        cands.sort(key=lambda x: (-R.semelhanca(x["termo"], x["cand"]["rotulo"]),))
        for x in cands:
            forma = _baixa(x["cand"]["rotulo"])
            if Q.duplicata(d, fid, i, forma):
                continue
            if any(C.mesma_forma(forma, i, t, j) for j, t in adicionados):
                continue
            adicionados.append((i, forma))
            saida.append((fid, i, c, forma))
            break
    return saida


def cmd_validar(ctx, a, emite=print):
    """`termos validar [--gravar] [--listar] [--sem-consulta]`: a etapa 1, a listagem e a
    sugestão de versão nas células pendentes de idioma. Consulta os instrumentos só para a
    célula pendente, com ou sem `--gravar`; sem `--gravar`, nada é gravado. Com
    `--sem-consulta`, não consulta os instrumentos: cada célula pendente continua listada,
    sem candidatos, com a remissão a `termos sugerir`. Com `--gravar`, a sincronização sem
    busca (`sincroniza_sem_busca`), que inclui o candidato mais próximo que não recrie
    duplicata e retira as duplicatas."""
    if getattr(a, "json", False):
        from ..saida import em_verboso                             # noqa: PLC0415
        linhas = []
        # O documento JSON leva a listagem inteira, independente do modo de saída textual.
        with em_verboso(True):
            codigo = _validar(ctx, a, emite=linhas.append)
        imprime_json({"saida": linhas, "codigo": int(codigo)})
        return codigo
    return _validar(ctx, a, emite=emite)


def _validar(ctx, a, emite=print):
    gravar = getattr(a, "gravar", False)
    sem_consulta = getattr(a, "sem_consulta", False)
    if gravar and getattr(a, "listar", False):
        raise Uso("`--gravar` não se combina com `--listar`")
    if sem_consulta and gravar:
        raise Uso("`--sem-consulta` não se combina com `--gravar`")
    if sem_consulta and getattr(a, "versao", False):
        raise Uso("`--sem-consulta` não se combina com `--versao`")
    d = ctx.protocolo()
    lidas = _le_registro(ctx)
    tabelas = R.sincroniza(d, lidas, excecoes=_excecoes(ctx))
    _, celulas = etapa1(ctx, d)
    if sem_consulta:
        nativa = lingua_nativa(d["idiomas"])
        coletados = []
        fase3 = [(f["id"], no_da_linha(f, c, nativa), i,
                  "instrumentos não consultados (`--sem-consulta`): candidatos por "
                  f"`{CMD_SUGERE}`")
                 for f, c, i in celulas]
    else:
        coletados = coleta_das_celulas(d, celulas, _rede(ctx)) if celulas else []
        fase3 = [(x["fid"], x["no"], x["idioma"], x["texto"]) for x in coletados]
    if not gravar:
        return listagem(ctx, d, tabelas, emite, fase3=fase3)
    return sincroniza_sem_busca(ctx, d, tabelas, emite, fase3=fase3,
                                incluir=_inclusoes(d, coletados))


def coleta_das_celulas(d, celulas, rede):
    """[{fid, no, idioma, linha, termo, cand, texto}] dos candidatos em cada célula pendente, a
    partir dos termos nativos da linha: as relações deles nos instrumentos da língua nativa e
    o casamento exato no instrumento do idioma da célula (`idiomas.coleta_detalhada`). `cand`
    é o candidato estruturado (ou None), para a inclusão do `--gravar`. Não grava."""
    nativa = lingua_nativa(d["idiomas"])
    saida = []
    for f, c, i in celulas:
        no = no_da_linha(f, c, nativa)
        if not automaticos(d, f["id"], i):
            saida.append({"fid": f["id"], "no": no, "idioma": i, "linha": c, "termo": None,
                          "cand": None,
                          "texto": f"sem instrumento `Automático` em {i}: a sugestão "
                                   f"dos instrumentos é manual"})
            continue
        pedidos = [(f["id"], nativa, t, [i]) for t in f["linhas"][nativa][c]]
        for fid, origem, termo, alvo, texto, cand in idiomas.coleta_detalhada(
                d, pedidos, rede):
            saida.append({"fid": fid, "no": no, "idioma": alvo, "linha": c, "termo": termo,
                          "cand": cand, "texto": f"de {termo!r} ({origem}): {texto}"})
    return saida


def sugestoes_dos_instrumentos(d, celulas, rede):
    """[(faceta, nó, idioma, texto)] dos candidatos, em cada célula pendente, a partir dos
    termos nativos da linha. Não grava."""
    return [(x["fid"], x["no"], x["idioma"], x["texto"])
            for x in coleta_das_celulas(d, celulas, rede)]


def cmd_sugerir(ctx, a, emite=print):
    """`termos sugerir`: para cada célula pendente de idioma, os candidatos dos instrumentos
    a partir dos termos nativos da linha. Não grava e não depende da etapa 1."""
    d = ctx.protocolo()
    lidas = _le_registro(ctx)
    tabelas = R.sincroniza(d, lidas, excecoes=_excecoes(ctx))
    _, celulas = etapa1(ctx, d)
    emite(f"SUGESTÕES DOS INSTRUMENTOS — {len(celulas)} célula(s) pendente(s) de idioma "
          f"(nada é gravado: nem o registro nem o protocolo).")
    registra_resumo(f"medido: candidatos para {len(celulas)} célula(s) pendente(s) de "
                    f"idioma; nada foi gravado")
    fase3 = sugestoes_dos_instrumentos(d, celulas, _rede(ctx)) if celulas else []
    return listagem(ctx, d, tabelas, emite, fase3=fase3, comando="buscar")


def cmd_versoes(ctx, a, emite=print):
    """`termos validar --versao FACETA IDIOMA TERMO...`: conferência efêmera da versão de um termo
    nativo nos instrumentos `Automático` da faceta no idioma. Não grava."""
    d = ctx.protocolo()
    fid, idioma, termos = argumentos_da_versao(d, a)
    codigo = confere_versao(d, fid, idioma, termos, _rede(ctx), emite, ctx)
    registra_resumo(f"conferido: versão de {len(termos)} termo(s) em {fid}/{idioma}; "
                    f"nada foi gravado")
    return codigo


def plano_da_busca(d, arv, tabelas):
    """(trava global, termos a consultar, termos pulados) do `termos buscar --gravar`,
    calculados da mesma árvore dos Blocos 1 e 2 que a trava usa."""
    pular = termos_pulados(d, arv)
    aguardando = pendentes(d, tabelas)
    return (trava_global(arv), [t for t in aguardando if R.chave_de(t) not in pular],
            [t for t in aguardando if R.chave_de(t) in pular])


def _imprime_plano_da_busca(d, arv, tabelas, emite):
    """O plano da busca sem `--gravar`: o que trava, os termos que seriam consultados, com os
    instrumentos na ordem da tabela, e os pulados. Não é a listagem de `termos validar`."""
    trava, consultar, pulados = plano_da_busca(d, arv, tabelas)
    emite(f"TERMOS BUSCAR — plano do `--gravar` (nada gravado; nenhuma requisição): "
          f"{len(consultar)} termo(s) a consultar, {len(pulados)} pulado(s).")
    if trava:
        travam = [x for x in arv.itens if x[0] in TRAVA_GLOBAL]
        registra_resumo(f"conferido: o `termos buscar --gravar` está travado por "
                        f"{len(travam)} ocorrência(s) que travam toda a busca; "
                        f"nada foi gravado")
        emite("\nO `--gravar` não executaria a etapa 2: há ocorrência que trava toda a busca "
              "(Bloco 1.1, consistência do quadro, ou Bloco 2, sincronia do registro). Corrigir "
              "antes, pelo comando indicado em cada uma:")
        so = Arvore(d)
        so.geral = list(arv.geral)
        so.itens = travam
        so.formas = arv.formas
        for linha in _linhas_da_arvore(so, TRAVA_GLOBAL):
            emite(linha)
        return reprova(
            "corrigir as ocorrências que travam a busca, indicadas em cada uma com o "
            f"comando que a corrige, e repetir `{CMD_BUSCA}`")
    if consultar:
        emite("\nTermos que o `--gravar` consultaria (instrumentos na ordem da tabela):")
        for t in consultar:
            insts = ", ".join(i["sigla"] for i in automaticos(d, t["faceta"], t["idioma"]))
            emite(f"  - {R.nome(t)}: {insts}")
    if pulados:
        emite("\nTermos pulados por ocorrência dos Blocos 1.2 a 1.4 (ficam aguardando "
              "consulta; o motivo e o comando que corrige cada um estão em `python3 -m rsl "
              "termos validar`):")
        for t in pulados:
            emite(f"  - {R.nome(t)}")
    if not consultar and not pulados:
        emite("\nNenhum termo aguardando consulta.")
    emite(f"\nPara consultar e gravar: `{CMD_BUSCA}`. Pendências do quadro e do registro: "
          f"`python3 -m rsl termos validar`.")
    registra_resumo(f"conferido: plano do `termos buscar --gravar`; {len(consultar)} "
                    f"termo(s) a consultar, {len(pulados)} pulado(s); nada foi gravado")
    return Saida.OK


def _linhas_da_arvore(arv, fases):
    saida = []
    arv.imprime(saida.append, fases=fases)
    return saida


def cmd_buscar(ctx, a, emite=print):
    """`termos buscar [--gravar]`: a etapa 2, dos vocabulários controlados. Sem opção,
    imprime o plano do `--gravar` (o que trava, o que seria consultado e o que seria pulado),
    sem rede e sem gravar. As respostas vêm de `ctx.integracoes.tematres`."""
    d = ctx.protocolo()
    gravar = getattr(a, "gravar", False)
    lidas = _le_registro(ctx)
    tabelas = R.sincroniza(d, lidas, excecoes=_excecoes(ctx))
    if not gravar:
        return _imprime_plano_da_busca(d, pendencias12(ctx, d, tabelas), tabelas, emite)
    # A trava: antes de qualquer rede, e sem gravar o registro nem editar o protocolo.
    if etapa1_bloqueia(ctx, d, tabelas):
        arv = pendencias12(ctx, d, tabelas)
        emite(f"TERMOS BUSCAR — etapa 2 não executada: o `--gravar` aguarda a correção das "
              f"ocorrências que travam toda a busca (Bloco 1.1, consistência do quadro, e "
              f"Bloco 2, sincronia do registro). Nenhuma requisição foi feita, e nada foi "
              f"gravado.")
        arv.imprime(emite)
        emite(f"Detalhe e sugestões: `python3 -m rsl termos validar`.")
        return reprova(
            f"corrigir as ocorrências que travam a busca (consistência do quadro em "
            f"`[protocolo] controle_terminologico` e sincronia do registro em "
            f"`[protocolo] termos`), indicadas na listagem com o comando que corrige cada "
            f"uma, e repetir `{CMD_BUSCA}`")

    arv = pendencias12(ctx, d, tabelas)
    pular = termos_pulados(d, arv)
    rede = _rede(ctx)
    erro = None

    def grava():
        R.grava(ctx, tabelas)

    aguardando = pendentes(d, tabelas)
    pulados = [t for t in aguardando if R.chave_de(t) in pular]
    emite(f"TERMOS BUSCAR — {len(aguardando)} termo(s) aguardando consulta"
          + (f"; {len(pulados)} pulado(s) por ocorrência dos Blocos 1.2 a 1.4, que ficam "
             f"aguardando consulta até a correção:" if pulados else "."))
    for t in pulados:
        emite(f"  - pulado: {R.nome(t)}")
    if pulados:
        emite("Ocorrências e o comando que corrige cada uma: `python3 -m rsl termos validar`.")
    a_consultar = len(aguardando) - len(pulados)
    falhas_manifesto = []

    def ao_falhar(t, restantes, erro_fonte, historico):
        try:
            caminho_m = M.grava(d, ctx.config.caminho("temporarios.pasta"), t, restantes,
                                erro_fonte, historico, a_consultar - len(restantes) - 1,
                                registro=relativo(ctx.config.caminho("protocolo.termos")))
        except OSError as exc:
            falhas_manifesto.append(
                f"o manifesto da consulta manual não foi gravado em "
                f"{relativo(ctx.config.caminho('temporarios.pasta'))}: {exc}")
        else:
            emite(f"Manifesto da consulta manual gravado em {relativo(caminho_m)}.")
    try:
        feitas = consulta_pendentes(d, tabelas, rede, grava, emite, excecoes=_excecoes(ctx),
                                    pular=pular, ao_falhar=ao_falhar)
    except FonteExterna as e:
        erro, feitas = e, []
    if erro is None:
        # Outros idiomas: o termo consultado com recomendação e, na língua nativa, o termo
        # livre, de que se admitem sinônimos nas demais línguas.
        nativa = lingua_nativa(d["idiomas"])
        livres = {(f["id"], normaliza_termo(t)) for f in d["tabelas"]
                  for t in f["linhas"][nativa][R_LIVRE.interno]}
        pedidos = [(t["faceta"], t["idioma"], t["termo_informado"], None) for t in feitas
                   if t.get("classificacao_recomendada") in R.RECOMENDACOES
                   or (t["idioma"] == nativa and (t["faceta"], normaliza_termo(t["termo_informado"])) in livres)]
        try:
            linhas = []
            idiomas.propostas(d, pedidos, rede, linhas.append)
            if linhas:
                emite("\nTermos em outros idiomas (impressos; nunca gravados):")
                for x in linhas:
                    emite(f"  {x}")
        except FonteExterna as e:
            erro = FonteExterna(f"fase de outros idiomas: {e}. O registro já foi gravado; "
                                f"os candidatos não são gravados e saem de novo só se o "
                                f"termo for reconsultado.")
    emite(f"\n{len(feitas)} termo(s) consultado(s) e gravado(s) no registro. Pendências, "
          f"aceites e ações sobre o quadro: `python3 -m rsl termos validar`; aplicar as "
          f"ações: `{CMD_SINCRONIZA}`.")
    if erro is not None:
        if falhas_manifesto:
            raise FonteExterna(f"{erro} {falhas_manifesto[0]}") from None
        raise erro
    registra_resumo(f"gravado: {len(feitas)} termo(s) consultado(s) e gravado(s) no "
                    f"registro; {len(pulados)} termo(s) pulado(s); nada gravado no quadro")
    return Saida.OK
