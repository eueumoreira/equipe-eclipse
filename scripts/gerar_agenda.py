#!/usr/bin/env python3
"""Gera docs/agenda.json da semana seguinte a partir de dados/membros.json.

Regras: rodízio 24 horas, incluindo madrugada (12 blocos de 2h por dia,
começando em 00, 02, 04, ..., 22 — grade em docs/config.json).
2 canais por horário (um por tela), nunca a mesma pessoa nas duas
telas, rodízio justo (quem pegou menos horários na semana entra primeiro).
Horários vazios ficam como vaga aberta (null).
"""
import json, sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DAYS = ["segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo"]


def next_monday(today=None):
    today = today or date.today()
    return today + timedelta(days=(7 - today.weekday()) % 7 or 7)


def main():
    cfg = json.loads((ROOT / "docs/config.json").read_text(encoding="utf-8"))
    membros = json.loads((ROOT / "dados/membros.json").read_text(encoding="utf-8")).get("membros", [])
    monday = next_monday()
    if len(sys.argv) > 1:  # uso manual/teste: gerar_agenda.py AAAA-MM-DD (segunda)
        monday = date.fromisoformat(sys.argv[1])
    counts = {m["nome"]: 0 for m in membros}
    days = {}
    for i, day_name in enumerate(DAYS):
        day_date = (monday + timedelta(days=i)).isoformat()
        days[day_date] = {}
        for hour in cfg["slotHours"]:
            key = f"{hour:02d}:00"
            candidates = [m for m in membros if hour in m.get("disponibilidade", {}).get(day_name, [])]
            candidates.sort(key=lambda m: (counts[m["nome"]], m["nome"].lower()))
            chosen, seen = [], set()
            for m in candidates:
                if m["nome"] in seen:
                    continue
                seen.add(m["nome"])
                entry = {"nome": m["nome"], "plataforma": m["plataforma"], "canal": m["canal"]}
                if m.get("channelId"):
                    entry["channelId"] = m["channelId"]
                chosen.append(entry)
                counts[m["nome"]] += 1
                if len(chosen) == 2:
                    break
            while len(chosen) < 2:
                chosen.append(None)
            days[day_date][key] = chosen
    agenda = {
        "semanaDe": monday.isoformat(),
        "geradaAutomaticamente": True,
        "aviso": "Edite este arquivo no GitHub para trocar alguém de horário nesta semana. Domingo 18h ele é gerado de novo a partir de dados/membros.json.",
        "days": days,
    }
    out = ROOT / "docs/agenda.json"
    out.write_text(json.dumps(agenda, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Agenda da semana de {monday} gerada em {out} | horários por membro: {counts}")


if __name__ == "__main__":
    main()
