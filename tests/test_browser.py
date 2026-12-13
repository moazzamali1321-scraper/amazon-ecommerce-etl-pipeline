from src.extraction.browser import create_browser, close_browser
from selenium.webdriver.chrome.service import Service

def test_browser_initialization():

    driver = None

    try:
        driver = create_browser()

        assert driver is not None

        print("\nChrome browser launched successfully!")

    finally:
        if driver:
            close_browser(driver)