"""Capturas de la app de clubes con claves de prueba (se ejecuta en GitHub Actions)."""
import sys

from playwright.sync_api import sync_playwright

URL = "http://localhost:8501/"
OUT = sys.argv[1]


def login(browser, code):
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(URL)
    page.get_by_label("Clave de acceso").fill(code)
    page.get_by_role("button", name="Entrar").click()
    page.wait_for_timeout(5000)
    return page


def shot(page, name):
    page.wait_for_timeout(3000)
    page.screenshot(path=f"{OUT}/{name}.png")


def menu(page, section, item):
    page.locator('[data-testid="stHeader"]').get_by_text(section, exact=True).click()
    page.wait_for_timeout(800)
    page.get_by_text(item, exact=True).filter(visible=True).last.click()


with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(URL)
    shot(page, "0-acceso")
    page = login(browser, "prueba-club")
    shot(page, "1-inicio")
    try:
        page.locator('[data-testid="stHeader"]').get_by_text("Equipos", exact=True).click()
        shot(page, "2-desplegable")
        page.get_by_text("Cadete A", exact=True).filter(visible=True).last.click()
        shot(page, "3-equipo")
        page.locator('[class*="st-key-pl_"] button').nth(4).click()
        shot(page, "3b-jugador")
        page.locator('[data-testid="stSelectbox"]').click()
        page.get_by_role("option", name="Juvenil B", exact=True).click()
        shot(page, "3c-selector")
        menu(page, "Informes", "Atacantes")
        shot(page, "4-informes")
        menu(page, "Scout", "Jugadores a firmar")
        shot(page, "6-scout")
        menu(page, "Scout", "Comparador")
        shot(page, "7-comparador")
        menu(page, "Partidos", "Próximos partidos y horarios")
        shot(page, "8-partidos")
        menu(page, "Temporada 27-28", "Planificador")
        shot(page, "9-planificador")
        boxes = page.locator('[class*="st-key-pick_"]')
        print("HTML-SELECTOR", boxes.first.inner_html())
        for slot in ("POR1_0", "DFC1_0", "DFC2_0", "DC1_0", "DC1_1"):
            page.locator(f'[class*="{slot}"] input').first.click()
            page.keyboard.press("ArrowDown")
            page.wait_for_timeout(500)
            page.get_by_role("option").first.click()
            page.wait_for_timeout(2500)
        page.locator('[class*="DC1_0"]').scroll_into_view_if_needed()
        shot(page, "9b-planificador-lleno")
        page.locator('[class*="DC1_2"] input').first.click()
        page.keyboard.press("ArrowDown")
        shot(page, "9c-opciones")
    except Exception as error:  # la captura del fallo ayuda a corregirlo
        print(error)
        shot(page, "error")
    shot(login(browser, "prueba-gestor"), "5-gestor")
    browser.close()
