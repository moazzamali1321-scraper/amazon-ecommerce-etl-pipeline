
from src.extraction.browser import create_browser, close_browser


def main():
    driver = None

    try:
        driver = create_browser()

        print("Docker Chrome session created!")
        print("Browser:", driver.capabilities.get("browserName"))
        print("Version:", driver.capabilities.get("browserVersion"))

        driver.get("https://example.com")

        print("Page title:", driver.title)

        assert driver.title == "Example Domain"

        print("DOCKER BROWSER TEST PASSED")

    finally:
        close_browser(driver)


if __name__ == "__main__":
    main()
