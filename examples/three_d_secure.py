"""Pay with 3D Secure. Add "challenge" to use a card that asks the customer to confirm.

python examples/three_d_secure.py
python examples/three_d_secure.py challenge
"""

import os
import sys
import uuid

from nuvei import Nuvei, is_approved

# In the sandbox, the cardholder name and the amount decide how 3D Secure goes.
FRICTIONLESS = ("4000020951595032", "FL-BRW1", "150.00")
CHALLENGE = ("4000027891380961", "CL-BRW1", "151.00")
number, name, amount = CHALLENGE if "challenge" in sys.argv[1:] else FRICTIONLESS

card = {
    "cardNumber": number,
    "cardHolderName": name,
    "expirationMonth": "12",
    "expirationYear": "2030",
    "CVV": "217",
}
client = Nuvei(
    merchant_id=os.environ["NUVEI_MERCHANT_ID"],
    merchant_site_id=os.environ["NUVEI_MERCHANT_SITE_ID"],
    merchant_secret_key=os.environ["NUVEI_SECRET_KEY"],
    environment="test",
)

# Every call of one payment uses the same session token.
order = {
    "sessionToken": client.get_session_token()["sessionToken"],
    "clientUniqueId": f"example-{uuid.uuid4().hex}",
    "amount": amount,
    "currency": "USD",
    "billingAddress": {"country": "US", "email": "jane.smith@example.com"},
    "deviceDetails": {"ipAddress": "203.0.113.10"},
}

init = client.payments.init_payment(
    sessionToken=order["sessionToken"],
    clientUniqueId=order["clientUniqueId"],
    amount=order["amount"],
    currency=order["currency"],
    deviceDetails=order["deviceDetails"],
    paymentOption={"card": {**card, "threeD": {"methodNotificationUrl": "https://example.com/3ds/method"}}},
)
three_d = init["paymentOption"]["card"]["threeD"]
print("3D Secure supported:", three_d["v2supported"])

payment = client.payments.payment(
    **order,
    transactionType="Sale",
    relatedTransactionId=init["transactionId"],
    paymentOption={
        "card": {
            **card,
            "threeD": {
                "methodCompletionInd": "U",  # this script has no browser to run the fingerprinting in
                "version": three_d["version"],
                "notificationURL": "https://example.com/3ds/challenge",
                "merchantURL": "https://example.com",
                "platformType": "02",
                "v2AdditionalParams": {"challengeWindowSize": "05"},
                "browserDetails": {  # in a real checkout, read these in the customer's browser
                    "acceptHeader": "text/html,application/xhtml+xml",
                    "ip": "203.0.113.10",
                    "javaEnabled": "FALSE",
                    "javaScriptEnabled": "TRUE",
                    "language": "EN",
                    "colorDepth": "24",
                    "screenHeight": "900",
                    "screenWidth": "1440",
                    "timeZone": "0",
                    "userAgent": "Mozilla/5.0",
                },
            },
        }
    },
)

if is_approved(payment):
    print("Approved without a challenge:", payment["transactionId"])
elif payment["transactionStatus"] == "REDIRECT":
    print("Challenge needed. A web page posts cReq to", payment["paymentOption"]["card"]["threeD"]["acsUrl"])
    print("The framework examples linked in examples/README.md show the rest.")
else:
    print("Not approved:", payment["transactionStatus"], payment.get("gwErrorReason"))
