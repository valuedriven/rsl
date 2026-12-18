"""Busca: registro das execuções, derivação local das expressões não executadas, recuperação
das sementes, teste de fidelidade e expressão de controle de sensibilidade.

Executa-se nas bases a expressão que o protocolo declara executada, uma vez por base; a
controle, uma única vez, para medir o custo em recall da executada. As demais expressões que a
composição prova contidas na executada são calculadas aqui, sobre a exportação dela. A
composição, a executada, a expressão de controle, o recorte e os limiares vêm do protocolo
(`projeto mostrar --configuracao` exibe os valores em uso).

Corpus: a derivação, o conjunto derivado da fidelidade e a recuperação das sementes leem só
as execuções
registradas da executada; a expressão de controle e as execuções diretas das expressões de conferência ficam
de fora, e cada comando relata as lidas e as deixadas de fora, com o motivo. A sensibilidade
lê a executada e a expressão de controle, cada uma pela sua execução; a fidelidade lê a execução direta do
arquivo que recebe ou, sem ele, da execução registrada da expressão na base.

Vocabulário do casamento local: em cada base, os termos da string composta para ela (a mesma
composição que gera a consulta do procedimento de busca, com as formas de número e o radical
truncado) mais as formas de número de cada termo, também onde a base lematiza. Não há sufixo
de plural aproximado. Proximidade e restrição de campo não se reproduzem localmente: é o que
o teste de fidelidade mede.

O que este pacote NÃO faz: não exclui registro algum, não decide inclusão e não substitui
o teste de fidelidade. As contagens que produz são DERIVADAS e devem ser declaradas como tal
nas contagens da busca e no relatório.

Entradas (caminhos do config.toml): o protocolo; o registro das execuções (`[execucao]
registro`), escrito por `buscas importar`; o cache da exportação de cada execução
(`[temporarios] execucoes`); o arquivo de sementes (`[protocolo] sementes`); a cópia da coleção
do Zotero (`[temporarios] zotero`).

Saídas (`[saidas]` do config.toml): registros, contagens da busca, ordem de filtragem,
fidelidade por expressão, visão de leitura da sensibilidade por base e perda completa por
base. O juízo da sensibilidade (`elegivel`, `facetas`, `nota`) fica em `[execucao]
sensibilidade`, versionado.

Deduplicação: `corpus deduplicar` move as repetições das coleções de execução para a
subcoleção `duplicatas` do Zotero, por DOI ou título normalizado, e grava a contagem em
`duplicatas_removidas`. As análises continuam marcando `duplicata_de` na primeira ocorrência
do corpus; nada é apagado do acervo.
"""

import datetime

from .. import achados
from ..dominio.expressoes import (FACETA_EXCLUIDOS, I_EB, PAPEL_CONTROLE, PAPEL_EXECUTADA,
                                  derivaveis,
                                  grupos_em_facetas, prova_da_composicao)
from .. import adaptadores as A
from ..erros import ErroRSL, Reprovado, Uso


class Busca:
    """O que a busca usa do protocolo e da configuração, lido uma vez por subcomando.

    As sementes vêm de `ctx.zotero` — a coleção viva por padrão, ou o instantâneo com
    `--copia`. As cópias das execuções são conferidas com o Zotero no ponto único
    (`disponibiliza_execucao`), em `coleta`; `force` (`--rebaixar`) baixa de novo todas as
    cópias de execução usadas. Nada disso toca o instantâneo das sementes. Com
    `com_zotero=False`, o protocolo é lido sem a coleção de sementes: é a leitura de
    `corpus contar`, que não acessa o Zotero.
    """

    def __init__(self, ctx, force=False, com_zotero=True):
        self.force = bool(force)
        if com_zotero:
            d = ctx.protocolo()
        else:
            from ..dominio import carrega                              # noqa: PLC0415
            d = carrega(ctx, com_zotero=False)
        self.ctx, self.config, self.d = ctx, ctx.config, d
        # Memo das primitivas puras compartilhado pelas buscas do mesmo contexto; a chave de
        # cada entrada deriva do conteúdo, e o comando o descarta ao terminar.
        self.memo = getattr(ctx, "memo", None)
        self.faceta_de = {v["id"]: fid for fid, v in d["strings"].items()
                          if fid != FACETA_EXCLUIDOS}
        self.grupos = grupos_em_facetas(d["expressoes"], self.faceta_de)
        self.executada = d[PAPEL_EXECUTADA]
        self.controle = d[PAPEL_CONTROLE]
        self.ancoras = {f["id"] for f in d["facetas"] if f.get("ancora")}
        # Recorte temporal do protocolo, aplicado como CONFERÊNCIA: o filtro de ano vai na
        # consulta ou no filtro da página de cada base, e esta etapa não deveria retirar
        # registro. Registro sem ano legível NÃO é descartado. Sem teto declarado, o limite
        # superior é o ano corrente.
        self.ano_min = int(d["recorte"]["ano_min"])
        self.ano_max = int(d["recorte"]["ano_max"] or datetime.date.today().year)
        self.limite_divergencia = float(d["divergencia"])
        self.limite_sensibilidade = tuple(d["sensibilidade"])
        # Sigla da tabela de bases: chave de linha de comando e nome nas saídas; BDn: chave
        # do registro de execuções.
        self.sigla_de_bd = {b["id"]: b["sigla"] for b in d["bases"]}
        self.bd_de = {b["sigla"]: b["id"] for b in d["bases"]}
        problemas = prova_da_composicao(self.grupos, d["papeis"], self.faceta_de)
        if problemas:
            raise Reprovado(
                "composição das expressões incoerente: " + "; ".join(problemas),
                acao=achados.ORIENTACAO[achados.EXPRESSOES]([], self.ctx.config))
        self.derivaveis = derivaveis(self.grupos, self.executada, self.faceta_de.values())
        self._bases_recorte_local = None
        self._registro = None

    @property
    def registro(self):
        """O `Registro` das execuções, lido uma vez pelo `Contexto` (a cópia em memória ou o
        disco). A leitura é tolerante, como `Registro.le`: a base sem arquivo não reprova, e
        o erro de leitura fica no próprio registro."""
        if self._registro is None:
            from ..busca.registro import Registro                    # noqa: PLC0415
            self._registro, _ = Registro.le(self.ctx, self.d["bases"], busca=self)
        return self._registro

    @property
    def bases_recorte_local(self):
        """Siglas das bases cuja fonte declara o critério de intervalo com destino `local`.

        Lido das fontes na primeira consulta e guardado. Base cuja fonte não se lê não entra:
        o comando que a usar já falha ao lê-la."""
        if self._bases_recorte_local is None:
            from ..adaptadores import da_base                            # noqa: PLC0415
            siglas = set()
            for base in self.d["bases"]:
                try:
                    fonte = da_base(self.ctx, self.d, base["sigla"]).fonte
                except ErroRSL:
                    continue
                if any(c["destino"] == A.DESTINO_LOCAL
                       for c in fonte["dado"].get("criterios", [])):
                    siglas.add(base["sigla"])
            self._bases_recorte_local = frozenset(siglas)
        return self._bases_recorte_local

    def bd(self, base):
        """(BDn, sigla) da base pedida pela sigla ou pelo identificador; (None, texto) se
        não for nenhum dos dois."""
        s = str(base or "").strip()
        if s in self.bd_de:
            return self.bd_de[s], s
        if s.upper() in self.sigla_de_bd:
            return s.upper(), self.sigla_de_bd[s.upper()]
        return None, s

    def exige_bd(self, base):
        bd, sigla = self.bd(base)
        if bd is None:
            raise Uso(f"Base inválida: {base!r}. Use {self.bases_validas()} (tabela de bases "
                      f"do protocolo).")
        return bd, sigla

    def bases_validas(self):
        return (f"siglas {', '.join(self.bd_de)} ou identificadores "
                f"{', '.join(self.sigla_de_bd)}")

    def expressoes_validas(self):
        """Primeira e última da composição lida, na ordem declarada."""
        ids = list(self.grupos)
        return f"{ids[0]} a {ids[-1]}" if len(ids) > 1 else ids[0]

    def id_expressao(self, expr):
        """Identificador da expressão a partir de `EBn`, da inicial seguida do número ou só
        do número; None se não existir."""
        s = str(expr).strip().upper()
        for prefixo in (I_EB.prefixo, I_EB.prefixo[0]):
            if s.startswith(prefixo):
                s = s[len(prefixo):]
                break
        if not s.isdigit():
            return None
        ident = f"{I_EB.prefixo}{int(s)}"
        return ident if ident in self.grupos else None

    def exige_expressao(self, expr):
        ident = self.id_expressao(expr)
        if ident is None:
            raise Uso(f"Expressão inválida: {expr!r}. Use {self.expressoes_validas()}.")
        return ident
