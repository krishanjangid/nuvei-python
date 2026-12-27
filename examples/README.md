# Examples

One short script per task, with no web framework. They run in Nuvei's sandbox and use Nuvei's test cards.

```bash
pip install nuvei
export NUVEI_MERCHANT_ID=... NUVEI_MERCHANT_SITE_ID=... NUVEI_SECRET_KEY=...   # sandbox keys only
python examples/sale.py
```

| Script | What it does |
| --- | --- |
| [sale.py](sale.py) | Charge a card |
| [async_sale.py](async_sale.py) | The same, with the async client |
| [auth_settle.py](auth_settle.py) | Hold an amount, then take part of it |
| [void.py](void.py) | Cancel an authorization |
| [refund.py](refund.py) | Refund in two parts |
| [saved_card.py](saved_card.py) | Save a card, then charge it without the customer |
| [payout.py](payout.py) | Send money to a card used before |
| [three_d_secure.py](three_d_secure.py) | Pay with 3D Secure. Add `challenge` to see a challenge start |
| [handle_unknown_outcome.py](handle_unknown_outcome.py) | Find a payment whose answer was lost |
| [payment_page_link.py](payment_page_link.py) | Build a link to the payment page Nuvei hosts |
| [verify_payment_webhook.py](verify_payment_webhook.py) | Check a payment webhook. Needs only `NUVEI_SECRET_KEY` |
| [verify_event_webhook.py](verify_event_webhook.py) | Check a chargeback event. Needs only `NUVEI_SECRET_KEY` |
| [parse_dispute_event.py](parse_dispute_event.py) | Read a chargeback event. Needs no keys |
| [rest2_payment_beta.py](rest2_payment_beta.py) | REST 2.0 (Beta). Not run against Nuvei. Needs `NUVEI_V2_API_KEY` and `NUVEI_V2_ENTITY_ID` |

If your account uses MD5, add `algorithm="md5"` to the client and to the verify functions.

Sending raw card numbers from your server puts you in PCI scope. In production, collect cards with Nuvei's browser SDK and send the token.

## Complete apps

The same small shop in three frameworks, with 3D Secure in the browser, webhooks and refunds:

- [Django](https://github.com/krishanjangid/nuvei-python-django-example)
- [FastAPI](https://github.com/krishanjangid/nuvei-python-fastapi-example), with the async client
- [Flask](https://github.com/krishanjangid/nuvei-python-flask-example)
