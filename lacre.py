"""Lanca o lacre azul dentro de uma OS (tela Editar)."""
import config
from geocall import tela, esperar, por_texto


def editor_aberto(fr):
    return por_texto(fr, "div", "Adicionar Materiais").count() > 0


def fechar_editor(page):
    fr = tela(page)
    for nome in ("Cancela", "Fechar", "Fechar"):
        b = por_texto(fr, "button", nome)
        if b.count():
            b.last.click()
            page.wait_for_timeout(800)


def lancar_lacre(page, os_):
    fr = tela(page)
    mat = config.MATERIAL

    # 1. Editar
    linha = fr.locator(f"xpath=//td[normalize-space()='{os_}']/ancestor::tr[1]").first
    linha.locator("button.but").first.click()
    if not esperar(lambda: editor_aberto(fr), 30):
        return "ERRO: editor nao abriu"
    page.wait_for_timeout(600)
    if os_ not in fr.locator("body").inner_text():
        return "ERRO: editor abriu outra OS"
    if por_texto(fr, "td", mat).count():
        fechar_editor(page)
        return "PULOU: ja tinha " + mat

    # 2. Adicionar Materiais
    por_texto(fr, "div", "Adicionar Materiais").last.click()
    qtd = fr.locator("input[name=_nyXWFMAMMPQTA]:visible")
    if not esperar(lambda: qtd.count(), 20):
        return "ERRO: janela Adicionar nao abriu"
    page.wait_for_timeout(400)

    # 3. Lupa do Material (a ultima lupa visivel e a da janela Adicionar)
    lupa = fr.locator("img[id$='_event']:visible").last
    campo_material = "#" + lupa.get_attribute("id").replace("_event", "")
    lupa.click()
    cod = fr.locator("input[name=_syXWFMAMATCODICE]:visible")
    if not esperar(lambda: cod.count(), 20):
        return "ERRO: pesquisa de material nao abriu"

    # 4. Codigo + Tipo Deposito + Busca
    cod.first.click()
    cod.first.fill(mat)
    dep = fr.locator("select[name=_lyXWFMADSIID_XWFMLTDE]:visible")
    if dep.count():
        dep.first.select_option(config.DEPOSITO)
    page.wait_for_timeout(300)
    por_texto(fr, "button", "Busca").last.click()
    resultado = por_texto(fr, "td", mat)
    if not esperar(lambda: resultado.count(), 20):
        return "ERRO: lacre nao encontrado na pesquisa"
    page.wait_for_timeout(400)

    # 5. Selecionar o lacre na lista
    resultado.last.click()
    selecionado = lambda: fr.locator(campo_material).input_value() == mat
    if not esperar(selecionado, 10):
        if resultado.count():
            resultado.last.dblclick()
        if not esperar(selecionado, 10):
            return "ERRO: lacre nao foi selecionado"

    # 6. Quantidade + Salva (janela pequena)
    q = fr.locator("input[name=_nyXWFMAMMPQTA]:visible").first
    q.click()
    q.fill(config.QUANTIDADE)
    q.press("Tab")
    page.wait_for_timeout(300)
    por_texto(fr, "button", "Salva").last.click()
    esperar(lambda: fr.locator("input[name=_nyXWFMAMMPQTA]:visible").count() == 0, 15)
    page.wait_for_timeout(800)

    # 7. Confere e Salva a OS
    n = por_texto(fr, "td", mat).count()
    if n != 1:
        return f"PAROU SEM SALVAR: lacre aparece {n}x na OS"
    por_texto(fr, "button", "Salva").last.click()
    esperar(lambda: not editor_aberto(fr), 30)
    page.wait_for_timeout(2000)
    ainda = fr.locator(f"xpath=//td[normalize-space()='{os_}']").count()
    return "OK salvo" if not ainda else "SALVO? (OS ainda aparece na lista, confira)"
