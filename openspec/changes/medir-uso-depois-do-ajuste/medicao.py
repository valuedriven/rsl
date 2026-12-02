#!/usr/bin/env python3
"""Mede uso e latência do projeto no registro do OpenCode. Somente leitura.

Versão inicial, filtro por sessão: aceita só o corte em milissegundos, e mede
tudo (ou tudo até o corte). As tarefas 1.1 e 1.2 trocam o filtro para
mensagem/parte e acrescentam --antes e --depois.
"""
import json
import os
import re
import sqlite3
import statistics
import sys

DB = os.path.expanduser("~/.local/share/opencode/opencode.db")
PROJ = "28279107ce036208d196dc8683e717f1e7e6a25b"  # pasta do projeto


def medir(desde=None):
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    filtro, args = "", [PROJ]
    if desde:
        filtro = " and s.time_created < ?"
        args.append(desde)
    sess = [r["id"] for r in c.execute(
        "select s.id from session_v2 s where s.project_id=?" + filtro, args)]
    if not sess:
        return None
    q = ",".join("?" * len(sess))
    m = {"user": 0, "passos": 0, "in": 0, "cache": 0, "out": 0, "raciocinio": 0}
    ttft, total, passos200k, lentos60, lentos120 = [], [], 0, 0, 0
    for r in c.execute(
            f"select type, data from session_message where session_id in ({q})", sess):
        if r["type"] != "assistant":
            if r["type"] == "user":
                m["user"] += 1
            continue
        d = json.loads(r["data"])
        t, tk = d.get("time") or {}, d.get("tokens") or {}
        m["passos"] += 1
        m["in"] += tk.get("input", 0)
        m["cache"] += (tk.get("cache") or {}).get("read", 0)
        m["out"] += tk.get("output", 0)
        m["raciocinio"] += tk.get("reasoning", 0)
        if tk.get("input", 0) + (tk.get("cache") or {}).get("read", 0) > 200_000:
            passos200k += 1
        if t.get("created") and t.get("firstToken"):
            ttft.append((t["firstToken"] - t["created"]) / 1000)
        if t.get("created") and t.get("completed"):
            dt = (t["completed"] - t["created"]) / 1000
            total.append(dt)
            lentos60 += dt > 60
            lentos120 += dt > 120
    tool_mb, tools, leituras, truncadas, autoteste_s, autoteste_n = 0.0, 0, 0, 0, 0.0, 0
    for r in c.execute(
            f"select data from session_part where session_id in ({q}) and type='tool'", sess):
        d = json.loads(r["data"])
        st = d.get("state") or {}
        txt = "".join(x.get("text", "") for x in (st.get("content") or [])
                      if isinstance(x, dict))
        tool_mb += len(txt.encode())
        tools += 1
        if (st.get("metadata") or {}).get("truncated"):
            truncadas += 1
        if d.get("name") == "read":
            leituras += 1
        if d.get("name") == "shell":
            cmd = (st.get("input") or {}).get("command", "")
            if re.search(r"rsl\s+projeto\s+autoteste", cmd):
                tt = d.get("time") or {}
                if tt.get("ran") and tt.get("completed"):
                    autoteste_s += (tt["completed"] - tt["ran"]) / 1000
                autoteste_n += 1
    p90 = sorted(total)[int(len(total) * 0.9)] if total else 0
    return {
        "sessões": len(sess), "mensagens": m["user"], "passos": m["passos"],
        "tokens entrada": m["in"], "cache lido": m["cache"], "saída": m["out"],
        "raciocínio": m["raciocinio"],
        "tokens/passo": (m["in"] + m["cache"]) / m["passos"] if m["passos"] else 0,
        "passos/mensagem": m["passos"] / m["user"] if m["user"] else 0,
        "TTFT mediana s": statistics.median(ttft) if ttft else 0,
        "total mediana s": statistics.median(total) if total else 0,
        "total p90 s": p90, "passos >200k": passos200k,
        "passos >60 s": lentos60, "passos >120 s": lentos120,
        "ferramenta MB": tool_mb / 1e6, "chamadas": tools,
        "leituras": leituras, "truncadas": truncadas,
        "autoteste execuções": autoteste_n, "autoteste minutos": autoteste_s / 60,
    }


if __name__ == "__main__":
    corte = sys.argv[1] if len(sys.argv) > 1 else None
    r = medir(corte)
    if not r:
        print("sem sessões no recorte")
        sys.exit(0)
    for k, v in r.items():
        print(f"{k:22} {v:,.2f}" if isinstance(v, float) else f"{k:22} {v:,}")
