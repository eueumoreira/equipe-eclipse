#!/usr/bin/env python3
"""Processa uma issue de inscrição aprovada: lê o bloco ```json``` do corpo
da issue (arquivo de evento do GitHub Actions) e faz upsert em
dados/membros.json (chave: nome+plataforma+canal)."""
import json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORMS = {"kick", "twitch", "youtube", "tiktok"}
DAYS = {"segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo"}
# Rodízio 24 horas, incluindo madrugada: blocos de 2h começando em
# 00, 02, 04, 06, 08, ..., 22 (mesma grade de docs/config.json).
SLOT_HOURS = set(range(0, 24, 2))


def main():
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    body = event["issue"]["body"] or ""
    m = re.search(r"```json\s*(\{.*?\})\s*```", body, re.S)
    if not m:
        sys.exit("Sem bloco JSON na issue — nada a fazer.")
    novo = json.loads(m.group(1))
    for field in ("nome", "plataforma", "canal", "disponibilidade"):
        if not novo.get(field):
            sys.exit(f"Campo obrigatório faltando: {field}")
    if novo["plataforma"] not in PLATFORMS:
        sys.exit(f"Plataforma inválida: {novo['plataforma']}")
    disp = novo["disponibilidade"]
    if not isinstance(disp, dict) or not disp:
        sys.exit("Disponibilidade inválida.")
    limpa = {}
    for dia, horas in disp.items():
        if dia not in DAYS or not isinstance(horas, list):
            sys.exit(f"Dia inválido na disponibilidade: {dia}")
        validas = sorted({int(h) for h in horas if str(h).isdigit() and int(h) in SLOT_HOURS})
        if validas:
            limpa[dia] = validas
    if not limpa:
        sys.exit("Nenhum horário válido (blocos de 2h, 00h às 22h, incluindo madrugada).")
    novo["disponibilidade"] = limpa
    path = ROOT / "dados/membros.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    membros = data.get("membros", [])
    key = (novo["nome"].lower(), novo["plataforma"], novo["canal"].lower())
    membros = [x for x in membros if (x["nome"].lower(), x["plataforma"], x["canal"].lower()) != key]
    membros.append(novo)
    membros.sort(key=lambda x: x["nome"].lower())
    data["membros"] = membros
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Inscrição registrada: {novo['nome']} ({novo['plataforma']}) — total {len(membros)} membros.")


if __name__ == "__main__":
    main()
