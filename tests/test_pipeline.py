
from unittest.mock import patch

from src.pipeline import run_pipeline


SAMPLE_PRODUCT = {
    "asin": "B0TEST1234",
    "title": "Test Stainless Steel Water Bottle",
    "brand": "Test Brand",
    "price": "$24.99",
    "rating": "4.5 out of 5 stars",
    "review_count": "120 ratings",
    "category": "Sports",
    "availability": "In Stock",
    "description": "Test product description",
    "product_url": "https://www.amazon.com/dp/B0TEST1234",
    "thumbnail": "https://example.com/image1.jpg",
    "image_urls": [
        "https://example.com/image1.jpg",
        "https://example.com/image2.jpg"
    ]
}


@patch("src.pipeline.finish_etl_run")
@patch("src.pipeline.load_price_history", return_value=1)
@patch("src.pipeline.load_product_images", return_value=2)
@patch("src.pipeline.load_products", return_value=1)
@patch("src.pipeline.start_etl_run", return_value=100)
@patch("src.pipeline.run_extraction", return_value=[SAMPLE_PRODUCT])
def test_pipeline_success(
    mock_extraction,
    mock_start_run,
    mock_load_products,
    mock_load_images,
    mock_load_prices,
    mock_finish_run
):
    result = run_pipeline(product_limit=1)

    assert result["run_id"] == 100
    assert result["records_extracted"] == 1
    assert result["records_validated"] == 1
    assert result["records_rejected"] == 0
    assert result["records_loaded"] == 1
    assert result["images_loaded"] == 2
    assert result["prices_loaded"] == 1

    mock_extraction.assert_called_once_with(
        product_limit=1
    )
    mock_start_run.assert_called_once()
    mock_load_products.assert_called_once()
    mock_load_images.assert_called_once()
    mock_load_prices.assert_called_once()

    mock_finish_run.assert_called_once_with(
        run_id=100,
        status="success",
        records_extracted=1,
        records_loaded=1
    )


@patch("src.pipeline.finish_etl_run")
@patch("src.pipeline.load_price_history")
@patch("src.pipeline.load_product_images")
@patch("src.pipeline.load_products")
@patch("src.pipeline.start_etl_run", return_value=101)
@patch("src.pipeline.run_extraction", return_value=[
    {
        "asin": "INVALID",
        "title": "",
        "price": None,
        "rating": None,
        "review_count": None,
        "category": "Sports",
        "product_url": "invalid-url",
        "image_urls": []
    }
])

def test_pipeline_fails_when_no_valid_records(
    mock_extraction,
    mock_start_run,
    mock_load_products,
    mock_load_images,
    mock_load_prices,
    mock_finish_run
):
    import pytest

    with pytest.raises(ValueError, match="No valid product records"):
        run_pipeline()

    mock_load_products.assert_not_called()
    mock_load_images.assert_not_called()
    mock_load_prices.assert_not_called()

    mock_extraction.assert_called_once_with(
        product_limit=None
    )

    mock_finish_run.assert_called_once()

    assert mock_finish_run.call_args.kwargs["status"] == "failed"


@patch("src.pipeline.finish_etl_run")
@patch("src.pipeline.load_price_history", return_value=1)
@patch("src.pipeline.load_product_images", return_value=2)
@patch("src.pipeline.load_products", return_value=1)
@patch("src.pipeline.start_etl_run", return_value=102)
@patch("src.pipeline.run_extraction", return_value=[SAMPLE_PRODUCT])
def test_pipeline_product_limit(
    mock_extraction,
    mock_start_run,
    mock_load_products,
    mock_load_images,
    mock_load_prices,
    mock_finish_run
):
    result = run_pipeline(product_limit=5)

    mock_extraction.assert_called_once_with(
        product_limit=5
    )

    assert result["records_extracted"] == 1
    assert result["records_loaded"] == 1
