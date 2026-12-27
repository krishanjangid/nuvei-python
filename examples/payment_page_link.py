"""Build a link to the payment page Nuvei hosts. No request is sent."""

import os
import uuid

from nuvei import Nuvei

client = Nuvei(
    merchant_id=os.environ["NUVEI_MERCHANT_ID"],
    merchant_site_id=os.environ["NUVEI_MERCHANT_SITE_ID"],
    merchant_secret_key=os.environ["NUVEI_SECRET_KEY"],
    environment="test",
)

page = client.payment_page(
    merchant_unique_id=f"example-{uuid.uuid4().hex}",
    total_amount="25.00",
    currency="USD",
    user_token_id="customer-1001",
    item_name_1="Example item",
    item_amount_1="25.00",
    item_quantity_1="1",
    email="jane.smith@example.com",
    country="US",
)
print("Open this in a browser and pay with a test card:")
print(page.url)
