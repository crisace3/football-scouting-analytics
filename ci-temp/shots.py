"""Temporary: screenshot every screen with fictional data."""
import sys
from playwright.sync_api import sync_playwright

PAGES = ["Centro de mando", "Jugadores", "Ficha de jugador", "Comparador", "Mapa de talento",
         "Dispersión", "Seguimiento", "Partidos", "Datos y calidad"]
BASE = "http://localhost:8501"


def settle(page):
    page.wait_for_timeout(1500)
    page.wait_for_function("!document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=60000)
    page.wait_for_timeout(2000)


def login(page):
    page.goto(BASE)
    page.locator("input[type=password]").wait_for(timeout=90000)
    page.wait_for_timeout(1500)
    page.screenshot(path=f"shots/{page.viewport_size['width']}-00-acceso.png")
    page.locator("input[type=password]").fill("clave-de-prueba")
    page.get_by_role("button", name="Acceder").click()
    page.locator('[data-testid="stSidebar"]').wait_for(timeout=60000)
    settle(page)


def problems(page, label):
    n = page.locator('[data-testid="stException"]').count()
    if n:
        print(label, "EXCEPTION", page.locator('[data-testid="stException"]').first.inner_text())


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 1900})
    login(page)
    print("RADIO", page.locator('[data-testid="stSidebar"] [role="radiogroup"] label').nth(1).evaluate("e => e.outerHTML")[:2500])
    for i, name in enumerate(PAGES, 1):
        page.locator('[data-testid="stSidebar"] label', has_text=name).click()
        settle(page)
        page.screenshot(path=f"shots/1440-{i:02d}.png")
        problems(page, name)
        if name == "Comparador":
            print("TAG", page.locator('[data-testid="stMultiSelect"]').first.evaluate("e => e.outerHTML")[:2500])
        if name == "Ficha de jugador":
            for t, tab in enumerate(["Rol", "Evaluación", "Datos y fuentes", "Editar"], 1):
                page.get_by_role("tab", name=tab).click()
                page.wait_for_timeout(1500)
                page.screenshot(path=f"shots/1440-{i:02d}-{t}.png")
    phone = browser.new_page(viewport={"width": 390, "height": 1600})
    login(phone)
    phone.screenshot(path="shots/390-01.png")
    browser.close()
