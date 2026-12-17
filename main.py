"""
Robo: lanca LACRE AZUL (1100000127) nas OSs da aba Revisar baixa mobile.

Rodar:  python main.py
"""
import csv
import sys
from datetime import datetime

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

import config
from geocall import log, login, abrir_revisar_baixa, buscar, ler_lista
from lacre import lancar_lacre, fechar_editor


def registrar(os_, tss, resultado):
    novo = not config.ARQUIVO_RESULTADO.exists()
    with open(config.ARQUIVO_RESULTADO, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        if novo:
            w.writerow(["data_hora", "os", "tss", "resultado"])
        w.writerow([f"{datetime.now():%d/%m/%Y %H:%M:%S}", os_, tss, resultado])


def main():
    if not config.USUARIO or not config.SENHA:
        sys.exit("Preencha GEOCALL_USUARIO e GEOCALL_SENHA no arquivo .env")

    log(f"Periodo {config.DATA_INICIO} a {config.DATA_FIM}")

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome", headless=False)  # usa o Chrome instalado
        except Exception:
            browser = p.chromium.launch(headless=False)
        page = browser.new_page(viewport={"width": 1500, "height": 900})
        page.set_default_timeout(30000)

        login(page)
        abrir_revisar_baixa(page)
        buscar(page)

        tentadas, feitas, erros = set(), 0, 0
        while True:
            lista = ler_lista(page)

            for item in lista:
                if item["os"] in tentadas:
                    continue
                if item["tss"] not in config.TSS_AZUL or item["temLacre"]:
                    tentadas.add(item["os"])
                    motivo = "PULOU: ja tem lacre" if item["temLacre"] else "PULOU: TSS fora da lista"
                    log(f"{item['os']} (TSS {item['tss']}): {motivo}")
                    registrar(item["os"], item["tss"], motivo)

            prox = next((i for i in lista if i["os"] not in tentadas), None)
            if not prox:
                log("Nao ha mais OS para lancar nesta busca.")
                break

            tentadas.add(prox["os"])
            try:
                r = lancar_lacre(page, prox["os"])
            except PWTimeout:
                r = "ERRO: tempo esgotado"
            except Exception as e:
                r = f"ERRO: {e}"
            log(f"{prox['os']} (TSS {prox['tss']}): {r}")
            registrar(prox["os"], prox["tss"], r)

            if r.startswith("OK"):
                feitas += 1
                erros = 0
            elif r.startswith(("ERRO", "PAROU")):
                erros += 1
                if r.startswith("PAROU") or erros >= 3:
                    log("Parando por seguranca. Confira a tela do navegador.")
                    break
                fechar_editor(page)
                buscar(page)

            if config.LIMITE and feitas >= config.LIMITE:
                log(f"Atingi o LIMITE de {config.LIMITE} OSs.")
                break
            page.wait_for_timeout(800)

        log(f"Fim: {feitas} OS(s) com lacre lancado. Detalhes em {config.ARQUIVO_RESULTADO.name}")
        input("Aperte Enter para fechar o navegador...")
        browser.close()


if __name__ == "__main__":
    main()