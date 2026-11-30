"""Identificação dos mesários nos logs das urnas: números de título repetidos em mais de uma seção.
Gera analise/MESARIOS.md e dados/derivados/mesarios_repetidos_2026.csv.

Fonte: logs completos das urnas de AC, RR e AP, do pacote de cada turno. O pacote do 2º turno também traz linhas
do dia do 1º turno, mas elas são da urna física, que pode ter servido outra seção no 1º turno; por isso cada turno é
lido do seu próprio pacote. Para cada seção e turno: títulos registrados como mesário ("Mesário X registrado"), se
eram eleitores da seção, e a hora de cada eleitor que cada mesário liberou ("Mesário X habilitou o eleitor").

    python3 analise/mesarios.py
"""
import hashlib
import os
import zipfile
from collections import defaultdict

import pandas as pd

from carregar import RAIZ, carregar, fuso
from estatistica import fmt, md
from imagem_bu import PASTA_URNA
from logs_urna import linhas_log

SAIDA = os.path.join(RAIZ, "analise", "MESARIOS.md")
CSV = os.path.join(RAIZ, "dados", "derivados", "mesarios_repetidos_2026.csv")
DIAS = {"04/10/2026": 1, "25/10/2026": 2}
UF_TITULO = {"01": "SP", "02": "MG", "03": "RJ", "04": "RS", "05": "BA", "06": "PR", "07": "CE", "08": "PE", "09": "SC",
             "10": "GO", "11": "MA", "12": "PB", "13": "PA", "14": "ES", "15": "PI", "16": "RN", "17": "AL", "18": "MT",
             "19": "MS", "20": "DF", "21": "SE", "22": "AM", "23": "RO", "24": "AC", "25": "AP", "26": "RR", "27": "TO",
             "28": "ZZ"}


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


def ler_secao(jez, desloc_h, turno):
    """{título: {"eleitor": bool|None, "horas": [minutos em Brasília de cada ação do mesário]}} no dia do turno."""
    reg = {turno: defaultdict(lambda: {"eleitor": None, "horas": [], "digital_conferiu": None})}
    ultima_digital = None  # resultado da última leitura de digital de mesário: True confere, False não confere
    for ln in linhas_log(jez):
        if DIAS.get(ln[:10]) != turno:
            continue
        p = ln.split("\t")
        if len(p) < 5:
            continue
        if p[4].startswith("Pedido de leitura da biometria do mesário"):
            ultima_digital = None
        elif p[4].startswith("Digital capturada não corresponde a digital do eleitor"):
            ultima_digital = False
        elif p[4].startswith("Realizada a conferência da biometria do mesário") and ultima_digital is not False:
            ultima_digital = True
        if not p[4].startswith("Mesário "):
            continue
        partes = p[4].split()
        if len(partes) < 3 or not partes[1].isdigit():
            continue
        t, resto = partes[1], " ".join(partes[2:])
        minuto = (int(p[0][11:13]) + desloc_h) * 60 + int(p[0][14:16])
        r = reg[turno][t]
        if resto == "é eleitor da seção":
            r["eleitor"] = True
            if r["digital_conferiu"] is not True:
                r["digital_conferiu"] = ultima_digital
        elif resto == "não é eleitor da seção":
            r["eleitor"] = False
        if resto in ("registrado", "habilitou o eleitor", "já registrado"):
            r["horas"].append(minuto)
    return reg


def main():
    d = carregar()
    d = d[d.SG_UF.isin(["AC", "RR", "AP"])].copy()
    d["fuso"] = fuso(d).astype(int)
    from estatistica import locais
    loc = locais()
    d = d.merge(loc, on=["SG_UF", "CD_MUNICIPIO", "NR_ZONA", "NR_SECAO"], how="left")
    t1 = carregar(turno=1)[["SG_UF", "CD_MUNICIPIO", "NR_ZONA", "NR_SECAO", "QT_COMPARECIMENTO"]]
    d = d.merge(t1.rename(columns={"QT_COMPARECIMENTO": "COMP_1"}), on=["SG_UF", "CD_MUNICIPIO", "NR_ZONA", "NR_SECAO"], how="left")
    d["arquivo"] = ("o03221" + d.SG_UF.str.lower() + d.CD_MUNICIPIO.astype(int).map("{:05d}".format)
                    + d.NR_ZONA.astype(int).map("{:04d}".format) + d.NR_SECAO.astype(int).map("{:04d}".format) + "-log.jez")
    info = d.set_index("arquivo")
    linhas = []
    for turno, uf in [(t, u) for t in (1, 2) for u in ["AC", "RR", "AP"]]:
        pasta = PASTA_URNA.replace("2turno", f"{turno}turno")
        with zipfile.ZipFile(os.path.join(pasta, f"bu_imgbu_logjez_rdv_vscmr_2026_{turno}t_{uf}.zip")) as z:
            for n in z.namelist():
                # o código do pleito no nome do arquivo muda por turno (03220 no 1º, 03221 no 2º)
                chave = "o03221" + n[6:]
                if not n.endswith("-log.jez") or chave not in info.index:
                    continue
                s = info.loc[chave]
                for turno, regs in ler_secao(z.read(n), int(s.fuso), turno).items():
                    for t, r in regs.items():
                        if r["horas"] or r["eleitor"] is not None:
                            linhas.append({"turno": turno, "titulo": t, "SG_UF": s.SG_UF, "municipio": s.NM_MUNICIPIO,
                                           "zona": s.NR_ZONA, "local": s.NR_LOCAL_VOTACAO, "secao": s.NR_SECAO,
                                           "eleitor_da_secao": r["eleitor"], "digital_conferiu": r["digital_conferiu"], "primeira": min(r["horas"], default=None),
                                           "ultima": max(r["horas"], default=None), "acoes": len(r["horas"]),
                                           "comparecimento": int(s.QT_COMPARECIMENTO if turno == 2 else (s.COMP_1 if s.COMP_1 == s.COMP_1 else 0))})
    m = pd.DataFrame(linhas)
    m["valido"] = m.titulo.map(titulo_valido)
    m["uf_do_titulo"] = m.titulo.str[8:10].map(UF_TITULO)
    m["chave_secao"] = m.SG_UF + "-" + m.municipio + "-" + m.zona.astype(str) + "-" + m.secao.astype(str)

    L = ["# Mesários: números de título repetidos em mais de uma seção", "",
         "Fonte: logs completos das urnas de AC, RR e AP (5.703 seções), 1º e 2º turnos. Cada mesário é registrado na "
         "urna pelo número do título. Se o título é de um eleitor da seção, a urna confere a digital com o cadastro "
         "oficial; se não é, a urna captura a digital na hora e passa a usar essa captura, sem conferir o número com "
         "nenhum cadastro.", ""]
    resumo, casos = [], []
    for turno in (1, 2):
        x = m[m.turno == turno]
        por_tit = x.groupby("titulo").chave_secao.nunique()
        rep = por_tit[por_tit > 1].index
        r = x[x.titulo.isin(rep)]
        secoes = r.chave_secao.unique()
        comp = x.drop_duplicates("chave_secao").set_index("chave_secao").comparecimento
        resumo.append({"turno": f"{turno}º", "títulos de mesário distintos": x.titulo.nunique(),
                       "seções com mesário registrado": x.chave_secao.nunique(),
                       "títulos em mais de uma seção": len(rep), "seções envolvidas": len(secoes),
                       "votos nessas seções": int(comp.loc[secoes].sum())})
        for t, g in r.groupby("titulo"):
            g = g.sort_values("primeira")
            mesmo = lambda c: g[c].nunique() == 1  # noqa: E731
            nivel = ("mesmo local de votação" if mesmo("local") and mesmo("zona") and mesmo("municipio") else
                     "mesma zona, outro local" if mesmo("zona") and mesmo("municipio") else
                     "mesmo município, outra zona" if mesmo("municipio") else
                     "outro município, mesmo estado" if mesmo("SG_UF") else "outro estado")
            # menor intervalo entre ações registradas em seções diferentes
            ev = [(h, k) for _, row in g.iterrows() for h, k in [(row.primeira, row.chave_secao), (row.ultima, row.chave_secao)] if h is not None]
            ev.sort()
            gap = min((b[0] - a[0] for a, b in zip(ev, ev[1:]) if a[1] != b[1]), default=None)
            casos.append({"turno": turno, "titulo": pseudonimo(t), "secoes": g.chave_secao.nunique(), "onde": nivel,
                          "titulo_valido": bool(g.valido.iloc[0]), "uf_do_titulo": g.uf_do_titulo.iloc[0],
                          "ufs_das_secoes": ",".join(sorted(g.SG_UF.unique())),
                          "eleitor_em_quantas": int((g.eleitor_da_secao == True).sum()),  # noqa: E712
                          "menor_intervalo_min": gap, "secoes_lista": "; ".join(g.chave_secao)})
    rs = pd.DataFrame(resumo).set_index("turno")
    L += ["## Quantos", "", md(rs), ""]
    el = m[m.eleitor_da_secao == True]  # noqa: E712
    ver = el.groupby("turno").digital_conferiu.agg(
        registrados="size", conferiu=lambda v: int((v == True).sum()), nao_conferiu=lambda v: int((v == False).sum()))  # noqa: E712
    ver.index = [f"{k}º" for k in ver.index]
    L += ["## A urna confere quem é o mesário?", "",
          "Quando o título digitado é de um eleitor da seção, a urna compara a digital lida com a do cadastro. A tabela "
          "mostra quantos desses registros tiveram a digital conferida e quantos foram aceitos depois de uma leitura que "
          "não conferiu (o log registra \"Digital capturada não corresponde\" e, em seguida, o registro do mesário). "
          "Para mesários que não são eleitores da seção, não há conferência com cadastro nenhum.", "",
          md(ver.rename(columns={"registrados": "mesários eleitores da seção", "conferiu": "digital conferiu",
                                 "nao_conferiu": "registrado mesmo sem conferir"})), ""]
    c = pd.DataFrame(casos)
    c.to_csv(CSV, index=False)
    if len(c):
        tab = c.groupby(["turno", "onde"]).size().unstack(0, fill_value=0)
        tab.columns = [f"{k}º turno" for k in tab.columns]
        L += ["## Onde estão as seções que compartilham o mesmo título", "", md(tab), ""]
        q = pd.DataFrame({
            "dígitos verificadores válidos": c.groupby("turno").titulo_valido.mean().mul(100).round(1),
            "título é eleitor em 2 ou mais das seções": c.groupby("turno").eleitor_em_quantas.apply(lambda s: int((s >= 2).sum())),
            "título não é eleitor de nenhuma das seções": c.groupby("turno").eleitor_em_quantas.apply(lambda s: int((s == 0).sum())),
            "uso nas seções com menos de 10 min de diferença": c.groupby("turno").menor_intervalo_min.apply(lambda s: int((s < 10).sum())),
        })
        q.index = [f"{k}º turno" for k in q.index]
        L += ["## Características", "", md(q), ""]
        outro = c[c.onde.isin(["outro estado", "outro município, mesmo estado"])]
        if len(outro):
            L += ["## Casos entre municípios ou estados diferentes", "",
                  md(outro[["turno", "titulo", "onde", "uf_do_titulo", "ufs_das_secoes", "titulo_valido",
                            "eleitor_em_quantas", "menor_intervalo_min", "secoes_lista"]], index=False), ""]
    # votação das seções envolvidas × vizinhas do mesmo local
    linhas_v = []
    for turno in (1, 2):
        x = carregar(turno=turno)
        x = x[x.SG_UF.isin(["AC", "RR", "AP"])].merge(loc, on=["SG_UF", "CD_MUNICIPIO", "NR_ZONA", "NR_SECAO"], how="left")
        x["ch"] = x.SG_UF + "-" + x.NM_MUNICIPIO + "-" + x.NR_ZONA.astype(str) + "-" + x.NR_SECAO.astype(str)
        x["loc"] = x.SG_UF + x.CD_MUNICIPIO.astype(str) + "-" + x.NR_ZONA.astype(str) + "-" + x.NR_LOCAL_VOTACAO.astype(str)
        env = {s.strip() for lst in c[c.turno == turno].secoes_lista for s in lst.split(";")} if len(c) else set()
        x["env"] = x.ch.isin(env)
        viz = x[x["loc"].isin(x[x.env]["loc"])]
        for nome, g in [("seções com título repetido", viz[viz.env]), ("demais seções dos mesmos locais", viz[~viz.env])]:
            linhas_v.append({"turno": f"{turno}º", "grupo": nome, "seções": len(g),
                             "% Lula": round(g.V_13.sum() / (g.V_13.sum() + g.V_22.sum()) * 100, 2),
                             "comparecimento (%)": round(g.QT_COMPARECIMENTO.sum() / g.QT_APTOS.sum() * 100, 1)})
    L += ["## As seções com título repetido votaram diferente?", "",
          "Comparação com as outras seções dos mesmos locais de votação. \"% Lula\" = Lula ÷ (Lula + Flávio no 2º turno; "
          "Lula + Flávio no 1º turno também).", "", md(pd.DataFrame(linhas_v), index=False), ""]
    open(SAIDA, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
