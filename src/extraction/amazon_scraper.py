
import time
from pathlib import Path

from src.extraction.browser import create_browser, close_browser
from src.extraction.parser import parse_product_page
from src.utils.file_reader import read_product_urls
import json
from datetime import datetime, timezone
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data" / "amazon pets_links.txt"
OUTPUT_DIR = PROJECT_ROOT / "data" / "output"

RUN_TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

OUTPUT_FILE = OUTPUT_DIR / f"amazon_products_{RUN_TIMESTAMP}.jsonl"
# Amazon delivery location
DELIVERY_ZIP_CODE = "85001"


def set_delivery_zip_code(driver, zip_code):
    wait = WebDriverWait(driver, 20)
    # Step 1: Handle optional Continue to shopping popup

    optional_continue_xpath = (
        "//*[self::button or self::a]"
        "[contains(translate(normalize-space(.),"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
        "'abcdefghijklmnopqrstuvwxyz'),"
        "'continue to shopping')]"
    )

    try:
        continue_button = WebDriverWait(driver, 3).until(
            EC.element_to_be_clickable(
                (By.XPATH, optional_continue_xpath)
            )
        )

        continue_button.click()
        print("Initial Continue to shopping clicked.")

    except TimeoutException:
        print("Initial Continue popup not found. Skipping.")
    # Step 1: Open delivery location dialog
    location_button = wait.until(
        EC.element_to_be_clickable(
            (By.ID, "nav-global-location-popover-link")
        )
    )
    location_button.click()
    print("Delivery location dialog opened.")
    # print("\n--- PAGE DIAGNOSTICS ---")

    # Step 2: Enter ZIP code
    zip_input = wait.until(
        EC.visibility_of_element_located(
            (By.ID, "GLUXZipUpdateInput")
        )
    )

    zip_input.clear()
    zip_input.send_keys(zip_code)

    # Step 3: Submit ZIP code
    apply_button = wait.until(
        EC.element_to_be_clickable(
            (By.ID, "GLUXZipUpdate")
        )
    )
    apply_button.click()

    # Step 4: Wait for delivery confirmation
    continue_locator = (
        By.CSS_SELECTOR,
        ".a-popover-footer input#GLUXConfirmClose"
    )

    continue_button = wait.until(
        EC.element_to_be_clickable(continue_locator)
    )

    continue_button.click()

    print(f"Delivery ZIP code confirmed: {zip_code}")


def open_product_page(driver, product_url, timeout=30):
    """
    Open the requested Amazon product page
    and wait until its product title is available.
    """

    print(f"Opening product URL: {product_url}")

    driver.get(product_url)

    try:
        product_title = WebDriverWait(driver, timeout).until(
            EC.visibility_of_element_located(
                (By.ID, "productTitle")
            )
        )

        if not product_title.text.strip():
            raise RuntimeError("Product title is empty.")

        print("Product title loaded:", product_title.text.strip())

        return driver.current_url

    except TimeoutException:
        page_source = driver.page_source.lower()



def check_access_restriction(html, current_url):
    """
    Detect CAPTCHA or access-denied pages.
    """

    page_content = html.lower()
    current_url = current_url.lower()

    # restricted_markers = [
    #     "validatecaptcha",
    #     "robot check",
    #     "enter the characters you see below",
    #     "access denied",
    #     "automated access"
    # ]
    #
    # if "captcha" in current_url:
    #     return "CAPTCHA page detected"
    #
    # for marker in restricted_markers:
    #     if marker in page_content:
    #         return f"Access restriction detected: {marker}"

    return None


def save_product(product, output_file):
    """
    Save one product record as a JSONL line.
    """

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("a", encoding="utf-8") as file:
        json.dump(product, file, ensure_ascii=False)
        file.write("\n")


def select_product_records(records, product_limit=None):
    if product_limit is None:
        return records

    if not isinstance(product_limit, int) or product_limit <= 0:
        raise ValueError(
            "product_limit must be a positive integer or None"
        )

    return records[:product_limit]


def run_extraction(product_limit=None):
    records = read_product_urls(INPUT_FILE)

    total_records = len(records)

    records = select_product_records(
        records,
        product_limit
    )

    results = []

    print(f"Total input records: {total_records}")
    print(f"Records selected for extraction: {len(records)}")

    driver = None
    failed_records = 0
    successful_records = 0
    fatal_error = None
    try:
        # Initialize browser only once
        driver = create_browser()

        print("\nChrome browser opened.")

        # Open Amazon homepage first
        driver.get("https://www.amazon.com/")

        print("Amazon homepage opened.")
        print("Page title:", driver.title)
        print("Current URL:", driver.current_url)

        # Configure delivery location
        set_delivery_zip_code(driver, DELIVERY_ZIP_CODE)

        for index, record in enumerate(records, start=1):

            product_url = record["product_url"]
            category = record["category"]

            print(f"\nProcessing {index}/{len(records)}")
            print(f"URL: {product_url}")

            try:
                # Navigate to the actual product URL from the input file
                test_url = "https://www.amazon.com/dp/B0FRMXP7YZ"
                print("\n--- NAVIGATION DIAGNOSTIC ---")
                print("URL BEFORE NAVIGATION:", driver.current_url)

                driver.get(test_url)
                print("REQUESTED URL:", test_url)
                print("ACTUAL URL:", driver.current_url)
                try:
                    button_human=driver.find_element(By.CSS_SELECTOR,'label[class="a-size-medium a-text-bold"]')
                    driver.execute_script('arguments[0].click();',button_human)
                    time.sleep(2)
                    button_continue = driver.find_element(By.CSS_SELECTOR, 'button[class="a-button-text"]')
                    driver.execute_script('arguments[0].click();', button_continue)
                    time.sleep(2)
                except:
                    pass
                # driver.get(test_url)
                open_product_page(driver, product_url)
                # print('Product Page open now: ',test_url)
                # print("PAGE TITLE:", driver.title)

                html = driver.page_source
                current_url = driver.current_url

            except Exception as error:
                failed_records += 1

                print(f"\nBrowser/navigation error: {error}")
                print("Stopping extraction because browser state may be unreliable.")

                raise RuntimeError(
                    f"Browser failure while processing record {index}"
                ) from error

            # Check for access restrictions
            # restriction = check_access_restriction(
            #     html=html,
            #     current_url=current_url
            # )
            #
            # if restriction:
            #     failed_records += 1
            #     print(f"\nSTOPPING EXTRACTION: {restriction}")
            #     raise RuntimeError(restriction)

            # Step 1: Parse product information
            try:
                product = parse_product_page(
                    html=html,
                    product_url=product_url,
                    category=category
                )

                # Validate essential fields
                if not product.get("asin") or not product.get("title"):
                    raise ValueError("Missing ASIN or product title")

                # Add extraction timestamp
                product["scraped_at"] = datetime.now(
                    timezone.utc
                ).isoformat()

            except Exception as error:
                failed_records += 1

                print(f"Product parsing/validation error: {error}")
                continue

            # Step 2: Save product separately
            try:
                save_product(product, OUTPUT_FILE)

            except OSError as error:
                print(f"Output file error: {error}")
                raise

            results.append(product)
            successful_records += 1

            print(f"ASIN: {product['asin']}")
            print(f"Title: {product['title']}")
            print("Saved successfully!")

    except Exception as error:
        fatal_error = error
        print(f"\nFATAL EXTRACTION ERROR: {error}")


    finally:
        if driver:
            try:
                close_browser(driver)
            except Exception as error:
                print(f"Browser cleanup error: {error}")
    print("\n" + "=" * 45)
    print("EXTRACTION SUMMARY")
    print("=" * 45)

    print(f"Total input records: {total_records}")
    print(f"Records selected for extraction: {len(records)}")
    print(f"Failed records: {failed_records}")
    print(f"Output file: {OUTPUT_FILE}")

    print("=" * 45)

    if fatal_error:
        raise fatal_error

    return results


if __name__ == "__main__":
    run_extraction()



