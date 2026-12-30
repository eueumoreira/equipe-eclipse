#!/usr/bin/env python3
"""Gera docs/membros.json: lista pública de membros (nome/plataforma/canal).

O app (docs/app.html) lê essa lista pra pessoa se identificar e pontuar.
A fonte da verdade continua sendo dados/membros.json; este arquivo é só
o espelho público, regenerado ao registrar inscrição e ao gerar a agenda.
"""
import json
from pathlib import Path


def escrever_membros_publicos(root, membros):
    publicos, seen = [], set()
    for m in membros:
        key = (str(m.get("nome", "")).lower(), m.get("plataforma", ""), str(m.get("canal", "")).lower())
        if not m.get("nome") or key in seen:
            continue
        seen.add(key)
        publicos.append({"nome": m["nome"], "plataforma": m.get("plataforma", ""), "canal": m.get("canal", "")})
    publicos.sort(key=lambda m: (m["nome"].lower(), m["plataforma"]))
    data = {
        "aviso": "Lista pública de membros da Equipe Eclipse, gerada a partir de dados/membros.json. O app usa esta lista pra pessoa se identificar e pontuar.",
        "membros": publicos,
    }
    out = Path(root) / "docs/membros.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out
