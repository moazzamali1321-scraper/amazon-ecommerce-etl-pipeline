from selenium import webdriver
from selenium.webdriver.chrome.service import Service
import os

def create_browser():
    """
    Initialize and return a Chrome WebDriver instance.
    """

    service = Service('D:/chromedriver.exe')

    options = webdriver.ChromeOptions()

    # Remove automation flags
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    remote_url = os.getenv("SELENIUM_REMOTE_URL")
    if remote_url:
        print(f"Connecting to remote Selenium: {remote_url}")

        driver = webdriver.Remote(
            command_executor=remote_url,
            options=options
        )
    # driver = webdriver.Chrome(service=service, options=options)

    # Remove webdriver property
        driver.execute_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            })
            """)
    else:
        print("Starting local Chrome browser...")

        service = Service(executable_path="D:/chromedriver.exe")

        driver = webdriver.Chrome(
            service=service,
            options=options
        )
        driver.execute_script("""
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    })
                    """)
    return driver


def close_browser(driver):
    """
    Safely close the browser session.
    """

    if driver:
        driver.quit()