"""Mesários: números de título registrados em mais de uma seção no mesmo turno, no país inteiro.
Gera analise/MESARIOS.md e dados/derivados/mesarios_repetidos_2026.csv (títulos só como código anônimo).

Entrada: dados/derivados/mesarios_nacional/<turno>t_<UF>.csv.gz, extraídos do log de todas as urnas por
mesarios_nacional.py (cada turno lido do seu próprio pacote). Cada urna registra os mesários pelo número do título;
se o título é de eleitor da seção, a urna confere a digital com o cadastro, senão só guarda o número digitado e a
digital lida na hora.

    python3 analise/mesarios_nacional.py   # extrai (demora; retoma de onde parou)
    python3 analise/mesarios.py            # cruza
"""
import glob
import hashlib
import os
import unicodedata

import numpy as np
import pandas as pd

from carregar import RAIZ, carregar, fuso
from estatistica import ajustar, centrar, coef_cluster, desvio_grupo, especificacoes, fmt, junta_turnos, locais, md

SAIDA = os.path.join(RAIZ, "analise", "MESARIOS.md")
CSV = os.path.join(RAIZ, "dados", "derivados", "mesarios_repetidos_2026.csv")
PASTA = os.path.join(RAIZ, "dados", "derivados", "mesarios_nacional")
UF_TITULO = {"01": "SP", "02": "MG", "03": "RJ", "04": "RS", "05": "BA", "06": "PR", "07": "CE", "08": "PE", "09": "SC",
             "10": "GO", "11": "MA", "12": "PB", "13": "PA", "14": "ES", "15": "PI", "16": "RN", "17": "AL", "18": "MT",
             "19": "MS", "20": "DF", "21": "SE", "22": "AM", "23": "RO", "24": "AC", "25": "AP", "26": "RR", "27": "TO",
             "28": "ZZ"}
NIVEIS = ["mesma seção", "mesmo local de votação", "mesma zona, outro local", "mesmo município, outra zona",
          "outro município, mesmo estado", "outro estado", "envolve o exterior"]
CHAVE = ["SG_UF", "CD_MUNICIPIO", "NR_ZONA", "NR_SECAO"]


def pseudonimo(t):
    """Código estável no lugar do número do título (dado pessoal), para não publicar títulos de mesários."""
    return "m" + hashlib.sha256(("mesarios-2026:" + t).encode()).hexdigest()[:10]


def titulo_valido(t):
    """Confere os dígitos verificadores do título de eleitor (12 dígitos: 8 sequenciais + 2 da UF + 2 DV)."""
    if len(t) != 12 or not t.isdigit():
        return False
    seq, uf, dv = t[:8], t[8:10], t[10:]
    if uf not in UF_TITULO:
        return False
    d1 = sum(int(a) * b for a, b in zip(seq, range(2, 10))) % 11
    d2 = (int(uf[0]) * 7 + int(uf[1]) * 8 + (0 if d1 == 10 else d1) * 9) % 11
    especial = uf in ("01", "02")  # SP e MG: resto 0 vira 1
    d1 = 0 if d1 == 10 else (1 if d1 == 0 and especial else d1)
    d2 = 0 if d2 == 10 else (1 if d2 == 0 and especial else d2)
    return dv == f"{d1}{d2}"


def centroides():
    """(UF, nome do município no TSE) → (lat, lon) do ponto representativo do município na malha do IBGE."""
    import geopandas as gpd

    from graficos import NOME_IBGE

    def chave(uf, nome):
        s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().upper()
        return uf + "".join(ch for ch in s if ch.isalpha())

    ibge = pd.read_json(os.path.join(RAIZ, "dados", "ibge", "municipios.json.gz"))
    cod = dict(zip([chave(u, n) for u, n in zip(ibge["UF-sigla"], ibge["municipio-nome"])], ibge["municipio-id"].astype(str)))
    geo = gpd.read_file("/vsigzip/" + os.path.join(RAIZ, "dados", "ibge", "malha_municipios.json.gz"))
    pts = geo.set_index("codarea").geometry.representative_point()
    return cod, pts, chave, NOME_IBGE


def km(lat1, lon1, lat2, lon2):
    r = np.radians
    a = np.sin(r(lat2 - lat1) / 2) ** 2 + np.cos(r(lat1)) * np.cos(r(lat2)) * np.sin(r(lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def carregar_registros():
    partes = [pd.read_csv(f, dtype={"titulo": str, "segundos_locais": str}, low_memory=False) for f in sorted(glob.glob(os.path.join(PASTA, "*.csv.gz")))]
    m = pd.concat(partes, ignore_index=True)
    sem = m[m.titulo.isna()]
    m = m.dropna(subset=["titulo"]).copy()
    # nome do município, local de votação, comparecimento e fuso de cada seção
    sec = []
    for turno in (1, 2):
        d = carregar(turno=turno)[CHAVE + ["NM_MUNICIPIO", "QT_COMPARECIMENTO", "QT_APTOS", "V_13", "V_22"]].copy()
        d["turno"] = turno
        sec.append(d)
    sec = pd.concat(sec)
    for c in ["CD_MUNICIPIO", "NR_ZONA", "NR_SECAO"]:
        sec[c] = sec[c].astype(int)
    loc = locais()
    for c in ["CD_MUNICIPIO", "NR_ZONA", "NR_SECAO"]:
        loc[c] = loc[c].astype(int)
    sec = sec.merge(loc, on=CHAVE, how="left")
    sec["fuso"] = fuso(sec)
    m = m.merge(sec, on=["turno"] + CHAVE, how="left")
    m["secao"] = m.SG_UF + "-" + m.CD_MUNICIPIO.astype(str) + "-" + m.NR_ZONA.astype(str) + "-" + m.NR_SECAO.astype(str)
    m["local"] = m.SG_UF + "-" + m.CD_MUNICIPIO.astype(str) + "-" + m.NR_ZONA.astype(str) + "-" + m.NR_LOCAL_VOTACAO.astype(str)
    return m, sem, sec


def nivel(g):
    if (g.SG_UF == "ZZ").any() and g.secao.nunique() > 1:
        return "envolve o exterior"
    for nome, col in [("mesma seção", "secao"), ("mesmo local de votação", "local"), ("mesma zona, outro local", "zona_k"),
                      ("mesmo município, outra zona", "mun_k"), ("outro município, mesmo estado", "SG_UF")]:
        if g[col].nunique() == 1:
            return nome
    return "outro estado"


def menor_intervalo(g, col="mun_k"):
    """Menor diferença, em segundos (horário de Brasília), entre ações do mesmo título em lugares diferentes (`col`)."""
    ev = []
    for _, r in g.iterrows():
        if pd.isna(r.fuso) or not isinstance(r.segundos_locais, str):
            continue
        ev += [(int(s) + int(r.fuso) * 3600, r[col]) for s in r.segundos_locais.split()]
    ev.sort()
    gaps = [b[0] - a[0] for a, b in zip(ev, ev[1:]) if a[1] != b[1]]
    return min(gaps) if gaps else None


def main():
    m, sem, sec = carregar_registros()
    m["zona_k"] = m.SG_UF + "-" + m.CD_MUNICIPIO.astype(str) + "-" + m.NR_ZONA.astype(str)
    m["mun_k"] = m.SG_UF + "-" + m.CD_MUNICIPIO.astype(str)
    cod, pts, chave, nome_ibge = centroides()
    mun = m[["SG_UF", "NM_MUNICIPIO"]].drop_duplicates()
    mun = mun[mun.SG_UF != "ZZ"]
    mun["codarea"] = [cod.get(chave(u, nome_ibge.get((u, n), n))) for u, n in zip(mun.SG_UF, mun.NM_MUNICIPIO)]
    mun["lat"] = mun.codarea.map(lambda c: pts[c].y if c in pts.index else np.nan)
    mun["lon"] = mun.codarea.map(lambda c: pts[c].x if c in pts.index else np.nan)
    m = m.merge(mun[["SG_UF", "NM_MUNICIPIO", "lat", "lon"]], on=["SG_UF", "NM_MUNICIPIO"], how="left")

    logs_lidos = (m.groupby("turno").secao.nunique().reindex([1, 2]).fillna(0)
                  + sem.groupby("turno").size().reindex([1, 2]).fillna(0)).astype(int)
    L = ["# Mesários: o mesmo título registrado em mais de uma seção", "",
         "Fonte: log de todas as urnas do país, nos dois turnos, cada turno lido do seu próprio pacote "
         "(`mesarios_nacional.py`). Antes da votação, cada urna registra os mesários pelo número do título. Se o título "
         "é de um eleitor da seção, a urna compara a digital com a do cadastro; se não é, guarda o número digitado e a "
         "digital lida na hora, sem conferir com cadastro nenhum. O número no log é o número declarado.", ""]
    ativos = m[m.acoes > 0]
    resumo, casos = [], []
    for turno in (1, 2):
        x = ativos[ativos.turno == turno]
        n_sec = x.groupby("titulo").secao.nunique()
        rep = n_sec[n_sec > 1].index
        r = x[x.titulo.isin(rep)]
        secoes = r.secao.unique()
        comp = sec[sec.turno == turno].assign(secao=lambda s: s.SG_UF + "-" + s.CD_MUNICIPIO.astype(str) + "-"
                                              + s.NR_ZONA.astype(str) + "-" + s.NR_SECAO.astype(str)).set_index("secao").QT_COMPARECIMENTO
        resumo.append({"turno": f"{turno}º", "logs lidos": int(logs_lidos.get(turno, 0)),
                       "títulos de mesário distintos": x.titulo.nunique(),
                       "títulos em mais de uma seção": len(rep), "seções envolvidas": len(secoes),
                       "votos nessas seções": int(comp.reindex(secoes).sum())})
        for t, g in r.groupby("titulo"):
            nv = nivel(g)
            dist = None
            if nv in ("outro município, mesmo estado", "outro estado"):
                p = g.drop_duplicates("mun_k")[["lat", "lon"]].dropna().values
                if len(p) > 1:
                    dist = max(km(a[0], a[1], b[0], b[1]) for i, a in enumerate(p) for b in p[i + 1:])
            casos.append({"turno": turno, "titulo": pseudonimo(t), "valido": titulo_valido(t), "uf_do_titulo": UF_TITULO.get(t[8:10]),
                          "secoes": g.secao.nunique(), "onde": nv, "ufs": ",".join(sorted(g.SG_UF.unique())),
                          "municipios": "; ".join(sorted(set(g.SG_UF + "/" + g.NM_MUNICIPIO.fillna("?").str.title()))),
                          "eleitor_em": int((g.eleitor_da_secao == True).sum()),  # noqa: E712
                          "digital_conferiu_em": int((g.digital_conferiu == True).sum()),  # noqa: E712
                          "distancia_km": round(dist) if dist is not None else None,
                          "menor_intervalo_s": menor_intervalo(g) if nv in ("outro município, mesmo estado", "outro estado") else None,
                          "intervalo_secoes_s": menor_intervalo(g, "secao") if nv != "envolve o exterior" else None,
                          "secoes_lista": "; ".join(g.secao)})
    rs = pd.DataFrame(resumo).set_index("turno")
    c = pd.DataFrame(casos)
    c.to_csv(CSV, index=False)
    uniao = c.titulo.nunique()
    L += ["## Quantos", "", md(rs), "",
          f"Somando os dois turnos: {fmt(rs['títulos em mais de uma seção'].sum())} casos, {fmt(uniao)} títulos diferentes "
          f"(um mesmo título pode se repetir nos dois turnos), {fmt(rs['votos nessas seções'].sum())} votos nas seções envolvidas.", ""]

    tab = c.groupby(["onde", "turno"]).size().unstack("turno", fill_value=0).reindex(NIVEIS).dropna(how="all").fillna(0).astype(int)
    tab.columns = [f"{k}º turno" for k in tab.columns]
    med = c.groupby("onde").intervalo_secoes_s.median().div(60).round(0)
    tab["menor intervalo entre as seções, mediana (min)"] = med.reindex(tab.index).map(lambda v: "" if pd.isna(v) else f"{v:.0f}")
    L += ["## Onde ficam as seções que compartilham o mesmo título", "", md(tab), "",
          "O intervalo é a menor diferença de horário (Brasília) entre uma ação do título numa seção e outra ação dele em "
          "outra seção, no mesmo dia. Casos com o exterior ficam sem intervalo (o relógio segue o fuso de cada país).", ""]

    q = pd.DataFrame({
        "títulos com dígitos verificadores válidos (%)": c.groupby("turno").valido.mean().mul(100).round(1),
        "eleitor em 2 ou mais das seções": c.groupby("turno").eleitor_em.apply(lambda s: int((s >= 2).sum())),
        "digital conferida com o cadastro em 2 ou mais": c.groupby("turno").digital_conferiu_em.apply(lambda s: int((s >= 2).sum())),
        "eleitor de nenhuma das seções": c.groupby("turno").eleitor_em.apply(lambda s: int((s == 0).sum())),
    })
    q.index = [f"{k}º turno" for k in q.index]
    base = ativos.titulo.drop_duplicates().map(titulo_valido).mean() * 100
    L += ["## Características", "", md(q), "",
          f"Para comparar: entre todos os títulos de mesário do país (repetidos ou não), {base:.1f}% têm dígitos "
          "verificadores válidos. O restante são números digitados errado.", ""]

    el = ativos[ativos.eleitor_da_secao == True]  # noqa: E712
    ver = el.groupby("turno").digital_conferiu.agg(registrados="size", conferiu=lambda v: int((v == True).sum()),  # noqa: E712
                                                   nao=lambda v: int((v == False).sum()))  # noqa: E712
    ver["% sem conferir"] = (ver.nao / ver.registrados * 100).round(1)
    ver.index = [f"{k}º" for k in ver.index]
    L += ["## A urna confere quem é o mesário?", "",
          "Entre os mesários que eram eleitores da própria seção: quantos tiveram a digital conferida com o cadastro e "
          "quantos foram registrados depois de uma leitura que não conferiu (a urna anota a falha e segue).", "",
          md(ver.rename(columns={"registrados": "mesários eleitores da seção", "conferiu": "digital conferiu",
                                 "nao": "registrado sem conferir"})), ""]

    fora = c[c.onde.isin(["outro município, mesmo estado", "outro estado"])].copy()
    if len(fora):
        fora["menor intervalo"] = fora.menor_intervalo_s.map(
            lambda s: "" if pd.isna(s) else (f"{int(s) // 3600}h{int(s) % 3600 // 60:02d}" if s >= 3600 else f"{int(s) // 60} min {int(s) % 60} s"))
        fora["velocidade necessária (km/h)"] = [
            "" if pd.isna(s) or pd.isna(dk) else (">10.000" if s == 0 else f"{dk / (s / 3600):,.0f}".replace(",", "."))
            for s, dk in zip(fora.menor_intervalo_s, fora.distancia_km)]
        L += ["## Casos em municípios ou estados diferentes", "",
              "Distância em linha reta entre os municípios; intervalo = menor diferença de horário (Brasília) entre ações "
              "do mesmo título nos dois lugares. \"Eleitor em\" = em quantas das seções o título é de eleitor da seção.", ""]
        for nv in ["outro estado", "outro município, mesmo estado"]:
            f = fora[fora.onde == nv].sort_values(["turno", "distancia_km"], ascending=[True, False])
            if len(f):
                L += [f"### {nv.capitalize()} ({len(f)})", "",
                      md(f[["turno", "titulo", "uf_do_titulo", "municipios", "distancia_km", "menor intervalo",
                            "velocidade necessária (km/h)", "eleitor_em", "digital_conferiu_em", "valido"]]
                         .rename(columns={"titulo": "código", "uf_do_titulo": "UF do título", "distancia_km": "km",
                                          "eleitor_em": "eleitor em", "digital_conferiu_em": "digital conferiu em",
                                          "valido": "título válido"}), index=False), ""]

    j = junta_turnos()
    j["secao"] = j.SG_UF + "-" + j.CD_MUNICIPIO.astype(str) + "-" + j.NR_ZONA.astype(str) + "-" + j.NR_SECAO.astype(str)
    lv = locais()
    for k in ["CD_MUNICIPIO", "NR_ZONA", "NR_SECAO"]:
        lv[k] = lv[k].astype(int)
    j = j.merge(lv, on=CHAVE, how="left")
    j["local"] = j.mun + "-" + j.NR_ZONA.astype(str) + "-" + j.NR_LOCAL_VOTACAO.astype(str)
    linhas_v, linhas_r = [], []
    for turno in (1, 2):
        env = {s.strip() for lst in c[c.turno == turno].secoes_lista for s in lst.split(";")}
        mask = j.secao.isin(env)
        for col, rot in [("lula_1", "1º turno"), ("lula_2", "2º turno")]:
            b, se = coef_cluster(centrar(j[col] * 100, j.local), centrar(mask.astype(float), j.local), j.mun)
            linhas_v.append({"seções com título repetido no": f"{turno}º turno ({fmt(int(mask.sum()))} seções)",
                             "% Lula medida no": rot, "diferença (pontos)": round(b, 2),
                             "IC 95%": f"{b - 1.96 * se:+.2f} a {b + 1.96 * se:+.2f}"})
        if turno == 2:
            validos = j.loc[mask, "validos_2"].sum()
            for n, (tipo, fe, p) in especificacoes(j).items():
                b, se = desvio_grupo(j, ajustar(j, tipo, fe, p)[1], n, mask)
                linhas_r.append({"especificação": n, "desvio (pontos)": round(b, 3),
                                 "IC 95%": f"{b - 1.96 * se:+.3f} a {b + 1.96 * se:+.3f}",
                                 "efeito máximo no saldo (votos)": fmt(int(round(2 * (b + 1.96 * se) / 100 * validos)))})
    pior = max(int(r["efeito máximo no saldo (votos)"].replace(".", "")) for r in linhas_r)
    L += ["## As seções com título repetido votaram diferente?", "",
          "Cada seção comparada com as outras seções do mesmo local de votação (efeito fixo por local, erro-padrão "
          "agrupado por município), com a % de Lula (Lula ÷ (Lula + Flávio)) dos dois turnos. Se a repetição do "
          "título tivesse mudado votos, a diferença apareceria no turno em que ela aconteceu e não no outro.", "",
          md(pd.DataFrame(linhas_v), index=False), "",
          "Para as seções com título repetido no 2º turno, o desvio em relação ao previsto pelo 1º turno da própria "
          "seção, nas mesmas seis especificações usadas nas outras verificações. O efeito máximo no saldo é o limite "
          "superior do intervalo aplicado aos votos válidos dessas seções, nos dois sentidos (ganho de um é perda do "
          "outro).", "", md(pd.DataFrame(linhas_r), index=False), "",
          f"No pior caso, {fmt(pior)} votos de saldo, contra uma margem de 4.430.191.", ""]
    if len(sem):
        e = sem.assign(motivo=sem.erro.fillna("")).groupby(["turno", "motivo"]).size().rename("logs").reset_index()
        L += ["## Logs sem registro de mesário no dia", "", md(e, index=False), ""]
    open(SAIDA, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
