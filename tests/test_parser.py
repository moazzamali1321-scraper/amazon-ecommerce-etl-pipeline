from src.extraction.parser import parse_product_page


def test_parse_product_page():

    html = """
    <html>
        <body>
            <span id="productTitle">
                Stainless Steel Water Bottle
            </span>

            <a id="bylineInfo">
                Visit the YETI Store
            </a>

            <span class="a-price">
                <span class="a-offscreen">$24.99</span>
            </span>

            <span data-hook="rating-out-of-text">
                4.5 out of 5 stars
            </span>

            <span id="acrCustomerReviewText">
                1,250 ratings
            </span>

            <div id="productDescription">
                Insulated stainless steel water bottle.
            </div>

            <div id="availability">
                In Stock
            </div>

            <div id="altImages">
                <img src="https://example.com/image1.jpg">
                <img src="https://example.com/image2.jpg">
            </div>
        </body>
    </html>
    """

    product_url = (
        "https://www.amazon.com/example/dp/B0FRMXP7YZ"
    )

    product = parse_product_page(
        html=html,
        product_url=product_url,
        category="Sports"
    )

    assert product["asin"] == "B0FRMXP7YZ"
    assert product["title"] == "Stainless Steel Water Bottle"
    assert product["brand"] == "Visit the YETI Store"
    assert product["price"] == "$24.99"
    assert product["category"] == "Sports"
    assert len(product["image_urls"]) == 2

    print("\nParsed product:")
    print(product)