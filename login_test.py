"""
Selenium script: login no Research Stars (http://localhost:5173/login).

Preenche e-mail e senha, clica em "Entrar" e informa se o login foi
bem-sucedido. Selenium 4 baixa o ChromeDriver automaticamente (Selenium
Manager), entao nao e preciso instalar driver manualmente.

Uso:
    venv\\Scripts\\python.exe login_test.py            # com janela do Chrome
    venv\\Scripts\\python.exe login_test.py --headless # sem janela
"""

import sys

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException

LOGIN_URL = "http://localhost:5173/login"
EMAIL = "admin@ibmec.br"
PASSWORD = "admin123"


def build_driver(headless: bool) -> webdriver.Chrome:
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    options.add_argument("--disable-gpu")
    return webdriver.Chrome(options=options)


def login(driver: webdriver.Chrome) -> bool:
    """Executa o login e retorna True se foi bem-sucedido."""
    wait = WebDriverWait(driver, 15)

    driver.get(LOGIN_URL)

    # Os ids do MUI (:r3:, :r5:) sao gerados dinamicamente, entao usamos
    # o atributo name, que e estavel.
    email_input = wait.until(
        EC.visibility_of_element_located((By.NAME, "email"))
    )
    password_input = driver.find_element(By.NAME, "password")

    email_input.clear()
    email_input.send_keys(EMAIL)
    password_input.clear()
    password_input.send_keys(PASSWORD)

    # Botao "Entrar"
    submit_button = driver.find_element(
        By.CSS_SELECTOR, "button[type='submit']"
    )
    submit_button.click()

    # Sucesso = sair da pagina /login (redirecionamento pos-login).
    try:
        wait.until(lambda d: "/login" not in d.current_url)
        return True
    except TimeoutException:
        return False


def main() -> int:
    headless = "--headless" in sys.argv
    driver = build_driver(headless)
    try:
        success = login(driver)
        if success:
            print("RESULTADO: Login realizado com SUCESSO.")
            print(f"URL apos login: {driver.current_url}")
            return 0

        print("RESULTADO: FALHA no login (continuou em /login).")
        print(f"URL atual: {driver.current_url}")

        # Tenta capturar uma mensagem de erro exibida na tela, se houver.
        body = driver.find_element(By.TAG_NAME, "body").text.strip()
        if body:
            print("Texto da pagina:")
            print(body[:500])
        return 1
    finally:
        driver.quit()


if __name__ == "__main__":
    raise SystemExit(main())
