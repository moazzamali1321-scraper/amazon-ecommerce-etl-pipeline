from src.extraction.browser import create_browser, close_browser
from src.extraction.amazon_scraper import (
    set_delivery_zip_code,
    check_access_restriction,
    DELIVERY_ZIP_CODE
)


def test_delivery_zip_code():

    driver = None

    try:
        driver = create_browser()

        # Open Amazon homepage
        driver.get("https://www.amazon.com/")

        # Check whether Amazon restricts access
        restriction = check_access_restriction(
            html=driver.page_source,
            current_url=driver.current_url
        )

        if restriction:
            print(f"Access restriction: {restriction}")
            return

        # Set delivery ZIP code
        set_delivery_zip_code(
            driver,
            DELIVERY_ZIP_CODE
        )

        print("\nZIP code submission completed.")
        print("Please inspect the browser to verify the delivery location.")

        input("Press ENTER to close the browser...")

    finally:
        if driver:
            close_browser(driver)


if __name__ == "__main__":
    test_delivery_zip_code()