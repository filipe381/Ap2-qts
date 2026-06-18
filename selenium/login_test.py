"""
Teste Selenium: login no IBMEC Research Stars.

Versao adaptada para o pipeline (Jenkins + Selenium Grid + gravacao de video),
no mesmo padrao do ACs-qts:

- Roda como unittest e gera relatorio JUnit XML em test-reports/ (lido pelo Jenkins).
- Se SELENIUM_REMOTE_URL estiver definido, usa o navegador remoto do Grid
  (rodando em display virtual, para o sidecar de video gravar). Sem ele, abre
  o Chrome local (Selenium Manager baixa o driver automaticamente).

Sobre o 403/CORS: a API so libera CORS para http://localhost:5173. No Grid o
navegador roda em container, entao a pagina e SEMPRE aberta como localhost
(Origin valida) e "localhost" e resolvido para o host via --host-resolver-rules.
Assim funciona tanto na stack de producao (nginx) quanto na de dev (Vite),
independente do que a Jenkinsfile defina em LOGIN_URL.

Uso local:
    python login_test.py
"""

import os
import unittest
from urllib.parse import urlparse, urlunparse

import xmlrunner
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

REMOTE_URL = os.environ.get("SELENIUM_REMOTE_URL")
LOGIN_URL = os.environ.get("LOGIN_URL", "http://localhost:5173/login")
EMAIL = os.environ.get("LOGIN_EMAIL", "admin@ibmec.br")
PASSWORD = os.environ.get("LOGIN_PASSWORD", "admin123")
# Host real onde o frontend esta publicado (alcancavel a partir do container).
APP_HOST = os.environ.get("APP_HOST", "host.docker.internal")


def _force_localhost(url: str) -> str:
    """Reescreve o host da URL para localhost, preservando porta/caminho."""
    parts = urlparse(url)
    port = f":{parts.port}" if parts.port else ""
    return urlunparse(parts._replace(netloc=f"localhost{port}"))


# No Grid abrimos sempre como localhost (Origin valida); o host real e
# alcancado pelo resolver. Localmente usamos a URL como veio.
EFFECTIVE_LOGIN_URL = _force_localhost(LOGIN_URL) if REMOTE_URL else LOGIN_URL


class ResearchStarsLoginTest(unittest.TestCase):
    def setUp(self):
        opts = Options()
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--window-size=1280,900")

        if REMOTE_URL:
            # Mapeia localhost -> host real para a pagina (Origin localhost)
            # alcancar o frontend publicado no host. Override via env se preciso.
            resolver = os.environ.get(
                "SELENIUM_HOST_RESOLVER_RULES", f"MAP localhost {APP_HOST}"
            )
            if resolver:
                opts.add_argument(f"--host-resolver-rules={resolver}")
            # Grid: navegador em display virtual (sem --headless) p/ gravar video.
            self.driver = webdriver.Remote(command_executor=REMOTE_URL, options=opts)
        else:
            opts.add_argument("--headless=new")
            self.driver = webdriver.Chrome(options=opts)

        self.driver.set_page_load_timeout(30)

    def tearDown(self):
        self.driver.quit()

    def test_login_admin_com_sucesso(self):
        driver = self.driver
        wait = WebDriverWait(driver, 15)

        driver.get(EFFECTIVE_LOGIN_URL)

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

        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

        # Sucesso = sair da pagina /login (redirecionamento pos-login).
        wait.until(lambda d: "/login" not in d.current_url)
        self.assertNotIn("/login", driver.current_url)


if __name__ == "__main__":
    unittest.main(
        testRunner=xmlrunner.XMLTestRunner(output="test-reports"),
        failfast=False,
        buffer=False,
        catchbreak=False,
        exit=False,
    )
