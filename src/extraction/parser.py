import re

from bs4 import BeautifulSoup


def get_text(soup, selector, attribute=None):
    """
    Extract text or an HTML attribute safely.
    """

    element = soup.select_one(selector)

    if not element:
        return None

    if attribute:
        return element.get(attribute)

    return element.get_text(" ", strip=True)


def extract_asin(product_url):
    """
    Extract ASIN from an Amazon product URL.
    """

    match = re.search(r"/dp/([A-Z0-9]{10})", product_url)

    if match:
        return match.group(1)

    return None


def parse_product_page(html, product_url, category):
    """
    Parse product information from HTML using BeautifulSoup.
    """

    soup = BeautifulSoup(html, "html.parser")

    # Product title
    title = get_text(soup, "#productTitle")

    # Brand
    brand = get_text(soup, "#bylineInfo")

    # Price
    price = get_text(soup, ".a-price .a-offscreen")

    # Customer rating
    rating = get_text(soup, "span[data-hook='rating-out-of-text']")

    # Review count
    review_count = get_text(soup, "#acrCustomerReviewText")

    # Product description
    description = get_text(soup, "#productDescription")

    # Availability
    availability = get_text(soup, "#availability")

    # Product images
    image_urls = []

    for image in soup.select("#altImages img"):
        image_url = image.get("src")

        if image_url and image_url not in image_urls:
            image_urls.append(image_url)

    # Main image fallback
    if not image_urls:
        main_image = get_text(
            soup,
            "#landingImage",
            attribute="src"
        )

        if main_image:
            image_urls.append(main_image)

    # ASIN
    asin = extract_asin(product_url)

    # Main thumbnail
    thumbnail = image_urls[0] if image_urls else None

    return {
        "asin": asin,
        "title": title,
        "brand": brand,
        "price": price,
        "rating": rating,
        "review_count": review_count,
        "category": category,
        "availability": availability,
        "description": description,
        "product_url": product_url,
        "thumbnail": thumbnail,
        "image_urls": image_urls
    }