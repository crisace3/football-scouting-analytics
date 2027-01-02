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
        for slot in ("POR1_0", "DFC1_0", "DC1_0"):
            page.locator(f'[class*="st-key-free_{slot}"] button').filter(visible=True).first.click()
            page.wait_for_timeout(1500)
            if slot == "DC1_0":
                page.get_by_role("dialog").get_by_text("Cadete A", exact=True).click()
                shot(page, "9b-ventana")
            page.locator('[class*="st-key-opt_"] button:enabled').filter(visible=True).first.click()
            page.wait_for_timeout(2500)
        shot(page, "9c-campo")
        page.locator('[class*="st-key-plan_team"] input').click()
        page.get_by_role("option", name="Cadete A", exact=True).click()
        shot(page, "9f-cadete")
        page.locator('[class*="st-key-advice_list"]').filter(visible=True).first.hover()
        page.mouse.wheel(0, 400)
        shot(page, "9h-recomendados")
        page.locator('[class*="st-key-free_DC1_0"] button').filter(visible=True).first.click()
        shot(page, "9g-etiquetas")
        page.keyboard.press("Escape")
        page.locator('[class*="st-key-plan_team"] input').click()
        page.get_by_role("option", name="Juvenil A", exact=True).click()
        page.wait_for_timeout(2500)
        page.locator('[class*="st-key-free_DC1_1"] button').filter(visible=True).first.click()
        page.get_by_role("dialog").get_by_text("Ojeados", exact=True).click()
        shot(page, "9d-ojeados")
        page.keyboard.press("Escape")
        page.locator('[data-testid="stSelectbox"]').first.locator("input").click()
        page.get_by_role("option", name="Juvenil B", exact=True).click()
        page.wait_for_timeout(2500)
        page.locator('[class*="st-key-free_DC1_0"] button').filter(visible=True).first.click()
        page.get_by_role("dialog").get_by_text("Cadete A", exact=True).click()
        shot(page, "9e-bloqueado")
    except Exception as error:  # la captura del fallo ayuda a corregirlo
        print(error)
        shot(page, "error")
    shot(login(browser, "prueba-gestor"), "5-gestor")
    # formulario del entrenador, con una base de datos de mentira
    coach = browser.new_page(viewport={"width": 390, "height": 844})
    coach.goto("http://localhost:8502/?parte=demo")
    coach.wait_for_timeout(5000)
    coach.get_by_label("PIN del equipo").fill("1234")
    coach.get_by_role("button", name="Continuar").click()
    coach.wait_for_timeout(4000)
    shot(coach, "10-formulario-movil")
    coach.get_by_text("Titular 2", exact=True).scroll_into_view_if_needed()
    coach.wait_for_timeout(1000)
    shot(coach, "10b-formulario-movil-jugadores")
    coach.set_viewport_size({"width": 1440, "height": 900})
    shot(coach, "11-formulario")
    browser.close()
