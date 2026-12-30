#!/usr/bin/env python3
"""Gera docs/agenda.json da semana seguinte a partir de dados/membros.json.

Regras: rodízio 24 horas, incluindo madrugada (12 blocos de 2h por dia,
começando em 00, 02, 04, ..., 22 — grade em docs/config.json).
2 canais por horário (um por tela), nunca a mesma pessoa nas duas
telas, rodízio justo (quem pegou menos horários na semana entra primeiro).
Horários vazios ficam como vaga aberta (null).

Pontuação: 1 ponto por minuto com o app aberto e pontuando (meta em
docs/config.json: pontosMetaSemanal, hoje 500). A semana de pontos vai
de domingo 18h a domingo 18h (America/Sao_Paulo) — o corte é a geração
da agenda, domingo às 18h. Só pega live na semana seguinte quem tiver
>= meta registrada em dados/pontos.json na semana que terminou.
Exceções: quem é novo (membro com "novo": true, primeira semana) entra
pra poder pontuar — a marca é desligada depois desta geração; e o
organizador ("organizador": true ou nome igual ao owner do config)
sempre entra.
"""
import json, sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from membros_publicos import escrever_membros_publicos

DAYS = ["segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo"]


def next_monday(today=None):
    today = today or date.today()
    return today + timedelta(days=(7 - today.weekday()) % 7 or 7)


def norm(nome):
    return str(nome or "").strip().lower()


def main():
    cfg = json.loads((ROOT / "docs/config.json").read_text(encoding="utf-8"))
    membros_data = json.loads((ROOT / "dados/membros.json").read_text(encoding="utf-8"))
    membros = membros_data.get("membros", [])
    monday = next_monday()
    if len(sys.argv) > 1:  # uso manual/teste: gerar_agenda.py AAAA-MM-DD (segunda)
        monday = date.fromisoformat(sys.argv[1])

    meta = int(cfg.get("pontosMetaSemanal") or 500)
    owner = norm(cfg.get("owner"))
    # Semana de pontos que terminou no domingo 18h desta geração:
    # começou no domingo anterior (segunda gerada - 8 dias).
    semana_pontos = (monday - timedelta(days=8)).isoformat()
    pontos_semana = {}
    pontos_path = ROOT / "dados/pontos.json"
    if pontos_path.exists():
        try:
            registrados = json.loads(pontos_path.read_text(encoding="utf-8")).get("semanas", {})
            pontos_semana = {norm(k): int(v) for k, v in (registrados.get(semana_pontos) or {}).items()}
        except (ValueError, TypeError, AttributeError) as e:
            print(f"AVISO: dados/pontos.json ilegível ({e}) — tratando todo mundo com 0 pontos.")

    def elegibilidade(m):
        """(pode pegar live?, motivo) pra esta geração."""
        if m.get("organizador") or norm(m["nome"]) == owner:
            return True, "organizador"
        if m.get("novo"):
            return True, "novo (primeira semana)"
        pts = pontos_semana.get(norm(m["nome"]), 0)
        if pts >= meta:
            return True, f"{pts} pontos"
        return False, f"{pts} pontos (meta {meta})"

    elegiveis, fora = [], []
    for m in membros:
        ok, motivo = elegibilidade(m)
        (elegiveis if ok else fora).append(m)
        print(f"  {'ENTRA' if ok else 'FORA '} {m['nome']} ({m['plataforma']}): {motivo}")

    counts = {m["nome"]: 0 for m in membros}
    days = {}
    for i, day_name in enumerate(DAYS):
        day_date = (monday + timedelta(days=i)).isoformat()
        days[day_date] = {}
        for hour in cfg["slotHours"]:
            key = f"{hour:02d}:00"
            candidates = [m for m in elegiveis if hour in m.get("disponibilidade", {}).get(day_name, [])]
            candidates.sort(key=lambda m: (counts[m["nome"]], m["nome"].lower()))
            chosen, seen = [], set()
            for m in candidates:
                if norm(m["nome"]) in seen:
                    continue
                seen.add(norm(m["nome"]))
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
        "aviso": "Edite este arquivo no GitHub para trocar alguém de horário nesta semana. Domingo 18h ele é gerado de novo a partir de dados/membros.json e dos pontos registrados em dados/pontos.json (meta de 500 pontos na semana anterior; novo entra na primeira semana).",
        "pontuacao": {
            "metaSemanal": meta,
            "semanaPontos": semana_pontos,
            "elegiveis": sorted({m["nome"] for m in elegiveis}, key=str.lower),
            "fora": sorted({m["nome"] for m in fora}, key=str.lower),
        },
        "days": days,
    }
    out = ROOT / "docs/agenda.json"
    out.write_text(json.dumps(agenda, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # A primeira semana do novo foi usada nesta geração: desliga a marca
    # pra semana seguinte ele precisar dos 500 pontos como todo mundo.
    consumidos = [m["nome"] for m in membros if m.get("novo")]
    if consumidos:
        for m in membros:
            if m.get("novo"):
                m["novo"] = False
        membros_data["membros"] = membros
        (ROOT / "dados/membros.json").write_text(
            json.dumps(membros_data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"Primeira semana consumida (novo=false): {sorted(set(consumidos), key=str.lower)}")
    escrever_membros_publicos(ROOT, membros)
    print(f"Agenda da semana de {monday} gerada em {out} | pontos da semana de {semana_pontos} | horários por membro: {counts}")


if __name__ == "__main__":
    main()
