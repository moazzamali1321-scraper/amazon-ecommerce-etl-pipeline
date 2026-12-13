
import os

from src.extraction.browser import create_browser, close_browser


def main():
    os.environ["SELENIUM_REMOTE_URL"] = "http://localhost:4444"

    driver = None

    try:
        driver = create_browser()

        print("Browser session created successfully!")
        print("Browser:", driver.capabilities.get("browserName"))
        print("Browser version:", driver.capabilities.get("browserVersion"))

        driver.get("https://example.com")

        print("Page title:", driver.title)

        assert driver.title == "Example Domain"

        print("REMOTE BROWSER TEST PASSED")

    finally:
        close_browser(driver)


if __name__ == "__main__":
    main()
