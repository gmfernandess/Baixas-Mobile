"""Funcoes para navegar no GeoCall: login, menus, busca e leitura da lista."""
import re
import time
from datetime import datetime

import config


def log(msg):
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)


def esperar(cond, segundos=20, passo=0.3):
    """Repete cond() ate dar verdadeiro ou acabar o tempo."""
    fim = time.time() + segundos
    while time.time() < fim:
        try:
            if cond():
                return True
        except Exception:
            pass
        time.sleep(passo)
    return False


def exato(texto):
    return re.compile(rf"^\s*{re.escape(texto)}\s*$")


def por_texto(fr, tag, texto):
    """Elementos visiveis cuja texto e exatamente 'texto'."""
    return fr.locator(f"{tag}:visible").filter(has_text=exato(texto))


def tela(page):
    """Frame onde o GeoCall desenha as telas (Servlet)."""
    for _ in range(60):
        for fr in page.frames:
            if "Servlet" in fr.url:
                return fr
        page.wait_for_timeout(500)
    raise RuntimeError("Nao achei a tela do GeoCall.")


def login(page):
    page.goto(config.URL)
    page.wait_for_timeout(2000)
    for _ in range(40):
        for fr in page.frames:
            senha = fr.locator("input[type=password]:visible, "
                               "input[placeholder*=pass i]:visible, input[name*=pass i]:visible")
            if senha.count():
                usuario = fr.locator("input[placeholder*=user i]:visible, input[name*=user i]:visible, "
                                     "input[type=text]:visible").first
                usuario.fill(config.USUARIO)
                senha.first.fill(config.SENHA)
                senha.first.press("Enter")
                log("Login enviado.")
                return
        page.wait_for_timeout(500)
    raise RuntimeError("Nao achei a tela de login.")


def abrir_revisar_baixa(page):
    fr = tela(page)

    def menu(nome, espera=20):
        item = por_texto(fr, "*", nome)
        if not esperar(lambda: item.count(), espera):
            raise RuntimeError(f"Nao achei '{nome}' na tela.")
        item.last.click()
        page.wait_for_timeout(1500)

    menu("Planejamento", 40)
    menu("Plano Diário")
    menu("Monitor Inconsistências")
    menu("Revisar baixa mobile")
    esperar(lambda: fr.locator("input[name=_dyXWFMAAGEDATAINIZIOESITO]:visible").count(), 20)
    log("Aba Revisar baixa mobile aberta.")


def buscar(page):
    fr = tela(page)
    for nome, valor in (("_dyXWFMAAGEDATAINIZIOESITO", config.DATA_INICIO),
                        ("_dyXWFMAAGEDATAFINEESITO", config.DATA_FIM)):
        campo = fr.locator(f"input[name={nome}]:visible").first
        campo.click()
        campo.press("Control+A")
        campo.type(valor, delay=30)
        campo.press("Tab")
    por_texto(fr, "button", "Busca").first.click()
    esperar(lambda: "Materiais Utilizados" in fr.locator("body").inner_text(), 30)
    page.wait_for_timeout(2500)
    log(f"Busca feita ({config.DATA_INICIO} a {config.DATA_FIM}).")


_JS_LISTA = r"""
() => {
  const vis = x => x && x.offsetParent !== null;
  const out = [];
  for (const td of document.querySelectorAll('td')) {
    if (!vis(td)) continue;
    const os = td.innerText.trim();
    if (!/^26\d{8}$/.test(os)) continue;
    const tr = td.closest('tr');
    const cels = [...tr.children].map(c => c.innerText.trim());
    const i = cels.indexOf(os);
    if (i < 0) continue;
    const tss = (cels[i + 1] || '').split(' - ')[0].trim();
    out.push({os, tss, temLacre: /LACRE/i.test(tr.innerText)});
  }
  return out;
}
"""


def ler_lista(page):
    """Lista de OSs na tela: [{'os', 'tss', 'temLacre'}]."""
    return tela(page).evaluate(_JS_LISTA)
