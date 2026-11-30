"""Extrai, do log de TODAS as urnas do país, os registros de mesário de cada seção nos dois turnos.

Lê direto do servidor do TSE, por download parcial, o pacote "arquivos transmitidos para totalização" de cada UF e
turno, e grava, para cada seção e título de mesário: se era eleitor da seção, se a digital conferiu, e o horário
(relógio local da urna, em segundos) de cada ação do mesário (registro, liberação de eleitor).

Saída em dados/derivados/mesarios_nacional/<turno>t_<UF>.csv.gz. Esses arquivos contêm números de título (dado
pessoal) e ficam fora do git; o cruzamento publicado (mesarios.py) usa só códigos anônimos.

    python3 analise/mesarios_nacional.py            # todas as UFs, dois turnos (retoma de onde parou)
    python3 analise/mesarios_nacional.py 2 SE RR    # só um turno e algumas UFs
"""
import io
import os
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import pandas as pd

from carregar import RAIZ
from logs_tardias import ArquivoRemoto, ler_membro
from logs_urna import linhas_log

PASTA = os.path.join(RAIZ, "dados", "derivados", "mesarios_nacional")
URL = "https://cdn.tse.jus.br/estatistica/sead/eleicoes/eleicoes2026/arqurnatot/bu_imgbu_logjez_rdv_vscmr_2026_{}t_{}.zip"
DIA = {1: "04/10/2026", 2: "25/10/2026"}
UFS = ["SP", "MG", "RJ", "BA", "RS", "PR", "PE", "CE", "PA", "SC", "MA", "GO", "PB", "ES", "PI", "AM", "RN", "AL",
       "MT", "DF", "MS", "SE", "RO", "TO", "AC", "AP", "RR", "ZZ"]
ACOES = ("registrado", "já registrado", "habilitou o eleitor")


def ler_log(jez, dia):
    """{título: [eleitor, digital_conferiu, [segundos das ações]]} no dia do turno, de todos os logs do pacote."""
    reg = {}
    ultima_digital = None
    for ln in linhas_log(jez):
        if not ln.startswith(dia):
            continue
        p = ln.split("\t")
        if len(p) < 5:
            continue
        msg = p[4]
        if msg.startswith("Pedido de leitura da biometria do mesário"):
            ultima_digital = None
            continue
        if msg.startswith("Digital capturada não corresponde a digital do eleitor"):
            ultima_digital = False
            continue
        if msg.startswith("Realizada a conferência da biometria do mesário"):
            if ultima_digital is not False:
                ultima_digital = True
            continue
        if not msg.startswith("Mesário "):
            continue
        partes = msg.split(" ", 2)
        if len(partes) < 3 or not partes[1].isdigit():
            continue
        t, resto = partes[1], partes[2]
        r = reg.setdefault(t, [None, None, []])
        if resto == "é eleitor da seção":
            r[0] = True
            if r[1] is not True:
                r[1] = ultima_digital
        elif resto == "não é eleitor da seção":
            r[0] = False
        elif resto in ACOES:
            h = p[0][11:19]
            r[2].append(int(h[:2]) * 3600 + int(h[3:5]) * 60 + int(h[6:8]))
    return reg


def processar(turno, uf):
    destino = os.path.join(PASTA, f"{turno}t_{uf}.csv.gz")
    if os.path.exists(destino):
        return destino, "já existia"
    url = URL.format(turno, uf)
    zf = zipfile.ZipFile(io.BufferedReader(ArquivoRemoto(url), buffer_size=1 << 22))
    infos = [i for i in zf.infolist() if i.filename.endswith("-log.jez")]
    dia = DIA[turno]

    def um(info):
        b = info.filename[:-8]
        chave = (b[6:8].upper(), int(b[8:13]), int(b[13:17]), int(b[17:21]))
        for tentativa in range(3):
            try:
                reg = ler_log(ler_membro(url, info), dia)
                break
            except Exception as e:  # registra e segue
                if tentativa == 2:
                    return [(*chave, None, None, None, 0, "", repr(e)[:100])]
        if not reg:
            return [(*chave, None, None, None, 0, "", "sem mesário no dia")]
        return [(*chave, t, r[0], r[1], len(r[2]), " ".join(map(str, sorted(r[2]))), "") for t, r in reg.items()]

    linhas = []
    with ThreadPoolExecutor(64) as ex:
        for res in ex.map(um, infos):
            linhas.extend(res)
    df = pd.DataFrame(linhas, columns=["SG_UF", "CD_MUNICIPIO", "NR_ZONA", "NR_SECAO", "titulo", "eleitor_da_secao",
                                       "digital_conferiu", "acoes", "segundos_locais", "erro"])
    df.insert(0, "turno", turno)
    os.makedirs(PASTA, exist_ok=True)
    df.to_csv(destino + ".part", index=False, compression="gzip")
    os.replace(destino + ".part", destino)
    return destino, f"{len(infos)} logs, {df.titulo.notna().sum()} registros, {int((df.erro.str.len() > 0).sum())} sem dados"


def main(args):
    turnos = [int(args[0])] if args and args[0] in ("1", "2") else [1, 2]
    ufs = [a.upper() for a in args[1:]] if args and args[0] in ("1", "2") else UFS
    tarefas = [(t, u) for u in ufs for t in turnos]
    with ProcessPoolExecutor(4) as ex:
        for (t, u), (dest, msg) in zip(tarefas, ex.map(processar, *zip(*tarefas))):
            print(f"{t}º turno {u}: {msg}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
