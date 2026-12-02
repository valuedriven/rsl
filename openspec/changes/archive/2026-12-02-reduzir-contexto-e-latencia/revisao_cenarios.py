#!/usr/bin/env python3
"""Classifica os cenários das specs para a revisão da tarefa 4.2. Somente leitura.

Contraprova pura: o THEN só afirma que o autoteste (ou o caso) falha ao desligar uma
regra, sem código, saída, arquivo, mensagem ou comando do produto. É o único tipo de
cenário que o critério da change autorizava retirar, e o script mostra quantos são, em
que requisitos estão e quantos requisitos ficariam sem cenário.

Uso: python3 revisao_cenarios.py [--lista]
"""
import pathlib
import re
import sys

SPECS = pathlib.Path(__file__).resolve().parents[3] / "openspec" / "specs"
CODIGOS = r"\b(USO|REPROVADO|PROTOCOLO_ILEGIVEL|DADOS|PARCIAL|FONTE_EXTERNA|CONFIGURACAO|OK)\b"
PUREZA = r"autoteste (falha|reprova)|o caso (falha|reprova)|chamada é recusada no próprio autoteste"


def cenarios():
    for spec in sorted(SPECS.glob("*/spec.md")):
        texto = spec.read_text()
        reqs = list(re.finditer(r"^### Requirement: (.+)$", texto, re.M))
        for i, req in enumerate(reqs):
            fim = reqs[i + 1].start() if i + 1 < len(reqs) else len(texto)
            bloco = texto[req.start():fim]
            scs = list(re.finditer(r"^#### Scenario: (.+)$", bloco, re.M))
            for j, sc in enumerate(scs):
                fim_sc = scs[j + 1].start() if j + 1 < len(scs) else len(bloco)
                corpo = bloco[sc.end():fim_sc].strip()
                yield spec.parent.name, req.group(1), sc.group(1), len(scs), corpo


def main():
    lista = "--lista" in sys.argv
    total = 0
    cita = puro = 0
    por_spec = {}
    vazios = []
    for spec, req, titulo, n_sc, corpo in cenarios():
        total += 1
        d = por_spec.setdefault(spec, [0, 0, 0])
        d[0] += 1
        if "autoteste" not in corpo:
            continue
        cita += 1
        d[1] += 1
        then = corpo.split("**THEN**")[-1]
        if re.search(PUREZA, then) and not re.search(CODIGOS, then):
            puro += 1
            d[2] += 1
            if lista:
                print(f"[{spec}] {titulo}")
    # requisitos só de contraprova pura
    for spec in por_spec:
        texto = (SPECS / spec / "spec.md").read_text()
        for m in re.finditer(r"^### Requirement: (.+)$", texto, re.M):
            fim = texto.find("\n### Requirement:", m.end())
            bloco = texto[m.start():fim if fim > 0 else len(texto)]
            scs = list(re.finditer(r"^#### Scenario: (.+)$", bloco, re.M))
            puros = 0
            for j, sc in enumerate(scs):
                f = scs[j + 1].start() if j + 1 < len(scs) else len(bloco)
                c = bloco[sc.end():f].strip()
                then = c.split("**THEN**")[-1]
                if ("autoteste" in c and re.search(PUREZA, then)
                        and not re.search(CODIGOS, then)):
                    puros += 1
            if puros and puros == len(scs):
                vazios.append((spec, m.group(1), len(scs)))

    print(f"\nspecs: {len(por_spec)}  cenários: {total}")
    print(f"citam o autoteste: {cita}  contraprova pura: {puro}")
    print(f"requisitos que ficariam sem cenário: {len(vazios)}")
    for v in vazios:
        print(f"  [{v[0]}] {v[1]} ({v[2]} cenário(s))")
    print("\npor spec: cenários / citam autoteste / contraprova pura")
    for spec, d in sorted(por_spec.items()):
        print(f"  {spec:32} {d[0]:4} / {d[1]:3} / {d[2]:3}")


if __name__ == "__main__":
    main()
