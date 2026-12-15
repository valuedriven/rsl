"""Códigos de saída, iguais em todos os subcomandos, e a regra de gravidade."""

import contextlib
import enum
import json
import sys


class Saida(enum.IntEnum):
    OK = 0
    REPROVADO = 1
    USO = 2
    CONFIGURACAO = 3
    PROTOCOLO_ILEGIVEL = 4
    DADOS = 5
    PARCIAL = 6
    FONTE_EXTERNA = 7


QUANDO = {
    Saida.OK: "a operação terminou e nada reprovou",
    Saida.REPROVADO: "uma conferência ou condição de aceite reprovou o conteúdo",
    Saida.USO: "argumento ou subcomando inválido",
    Saida.CONFIGURACAO: "config.toml ausente, inválido ou incompleto, ou protocolo inexistente",
    Saida.PROTOCOLO_ILEGIVEL: "protocolo, fonte de procedimento de busca, arquivo de "
                              "sementes, de exceções de flexão, resultado de sondagem ou "
                              "arquivo de avaliação fora da gramática que o leitor exige",
    Saida.DADOS: "arquivo alimentado, exportação ou arquivo de entrada ausente ou ilegível",
    Saida.PARCIAL: "autoteste sem falha, com casos não executados; validação agregada sem "
                   "reprovação, com conferência pulada",
    Saida.FONTE_EXTERNA: "fonte externa com erro, bloqueio, captcha ou limite excedido",
}

# Da mais grave para a menos grave: quando mais de uma condição ocorre, vale a primeira.
GRAVIDADE = (Saida.CONFIGURACAO, Saida.PROTOCOLO_ILEGIVEL, Saida.DADOS, Saida.FONTE_EXTERNA,
             Saida.REPROVADO, Saida.PARCIAL, Saida.USO, Saida.OK)


def mais_grave(*codigos):
    """O código de maior gravidade entre `codigos`; OK se não houver nenhum."""
    presentes = {Saida(c) for c in codigos if c is not None}
    return next((c for c in GRAVIDADE if c in presentes), Saida.OK)


def tabela():
    """A tabela de códigos, para a ajuda e para o README."""
    return "\n".join(f"  {c.value}  {c.name:<19} {QUANDO[c]}" for c in Saida)


def linha_final(codigo):
    """Última linha de toda saída diferente de OK: o nome do código."""
    codigo = Saida(codigo)
    return f"Código de saída: {codigo.value} {codigo.name}"


_DESTINOS_JSON = []


@contextlib.contextmanager
def em_json():
    """Reserva o stdout real para o documento JSON e desvia o resto para o stderr.

    O handler escreve o documento por `imprime_json`; qualquer saída incidental de uma
    função interna continua legível no stderr, sem corromper o objeto legível por máquina.
    A pilha de destinos mantém correta uma chamada aninhada — o autoteste executa comandos
    com `--json` dentro do próprio autoteste — devolvendo o destino anterior no fim.
    """
    _DESTINOS_JSON.append(sys.stdout)
    try:
        with contextlib.redirect_stdout(sys.stderr):
            yield
    finally:
        _DESTINOS_JSON.pop()


def imprime_json(dado):
    """Imprime `dado` como um documento JSON no destino reservado por `em_json`.

    Fora de `em_json`, ou quando o stdout corrente foi redirecionado depois dele (um teste
    que captura a saída do handler), o destino é o stdout corrente: só o redirecionamento do
    próprio `em_json` (stdout no stderr) faz valer o destino reservado.
    """
    destino = (_DESTINOS_JSON[-1] if _DESTINOS_JSON and sys.stdout is sys.stderr
               else sys.stdout)
    print(json.dumps(dado, ensure_ascii=False, indent=2, default=str), file=destino)
