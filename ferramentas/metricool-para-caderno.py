"""Junta as respostas do Metricool (getScheduledPosts) num metricool.json para a aba Gravação do caderno.
Uso: python3 ferramentas/metricool-para-caderno.py resposta1.json resposta2.json ... > metricool.json
Guarda só dia, hora, redes, título curto e situação, sem a legenda inteira, porque o repositório é público."""
import json, sys, re
from datetime import datetime, timezone, timedelta

NOMES = {"instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube", "gmb": "Google", "facebook": "Facebook"}
def titulo_de(p):
    for k in ("tiktokData", "youtubeData"):
        t = ((p.get(k) or {}).get("title") or "").strip()
        if t: return t
    tx = re.sub(r"\s+", " ", (p.get("text") or "").split("#")[0]).strip()
    if not tx: return ""
    frase = re.split(r"(?<=[.!?])\s", tx)[0]
    return frase if len(frase) <= 80 else frase[:77].rsplit(" ", 1)[0] + "..."

grupos = {}
for arq in sys.argv[1:]:
    dados = json.load(open(arq, encoding="utf-8"))
    for p in dados.get("data", []):
        if p.get("draft"): continue
        dt = p["publicationDate"]["dateTime"]
        dia, hora = dt[:10], dt[11:16]
        texto = re.sub(r"\W+", "", (p.get("text") or "").lower())[:60]
        tit = titulo_de(p)
        redes = []
        for pr in p.get("providers", []):
            rede = pr.get("network", "")
            if rede == "instagram" and (p.get("instagramData") or {}).get("type") == "TRIAL_REEL": rede = "teste"
            redes.append({"rede": rede, "situacao": {"PUBLISHED": "publicado", "ERROR": "erro"}.get(pr.get("status"), "agendado")})
        so_google = all(r["rede"] == "gmb" for r in redes)
        chave = (dia, "google-" + hora + str(p.get("id")) if so_google else (texto or tit or str(p.get("id"))))
        g = grupos.setdefault(chave, {"dia": dia, "hora": hora, "titulo": tit, "redes": [], "google": so_google})
        if hora < g["hora"]: g["hora"] = hora
        if not g["titulo"] and tit: g["titulo"] = tit
        for r in redes:
            if not any(x["rede"] == r["rede"] for x in g["redes"]): g["redes"].append(r)

posts = sorted(grupos.values(), key=lambda g: (g["dia"], g["hora"]))
agora = datetime.now(timezone(timedelta(hours=-3))).isoformat(timespec="minutes")
json.dump({"atualizado": agora, "posts": posts}, sys.stdout, ensure_ascii=False, indent=1)
