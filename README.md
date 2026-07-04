# Simplified Trading Bot — Binance Futures Testnet (USDT-M)

A small, structured CLI application for placing MARKET and LIMIT orders on
Binance's USDT-M Futures Testnet, with input validation, logging, and
error handling.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py         # Binance Futures Testnet client wrapper
    orders.py         # Order placement logic (validation -> client -> result)
    validators.py      # CLI input validation
    logging_config.py  # Centralized logging setup
  cli.py               # CLI entry point (argparse)
  requirements.txt
  README.md
  logs/                # Created automatically; bot.log written here
```

## Setup

### 1. Create a Binance Futures Testnet account

1. Go to https://testnet.binancefuture.com and log in with a GitHub account.
2. Once logged in, go to the API Key section of the testnet dashboard and
   generate an API key + secret. (This is a separate key from your real
   Binance account — it only works against the testnet.)
3. The testnet gives you a virtual USDT balance automatically, which is
   enough to place test orders.

### 2. Clone / download this repo and install dependencies

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set your API credentials

**Option A — `.env` file (recommended):**

```bash
cp .env.example .env
```

Then open `.env` and fill in your own key/secret:

```
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

`.env` is already listed in `.gitignore`, so it will never be committed.
The CLI loads it automatically via `python-dotenv` on startup.

**Option B — shell environment variables:**

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

On Windows (PowerShell):

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

Shell-exported variables take precedence over `.env` if both are set.

**Never** put real API keys directly into source files, commit them to
version control, or paste them into chat, tickets, or screenshots — treat
any key exposed that way as compromised and regenerate it.

## How to Run

**Market order (BUY):**

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Market order (SELL):**

```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.01
```

**Limit order (BUY):**

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 60000
```

**Limit order (SELL):**

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000
```

Sample output:

```
==================================================
ORDER REQUEST
==================================================
Symbol   : BTCUSDT
Side     : BUY
Type     : MARKET
Quantity : 0.01
==================================================

ORDER RESPONSE
==================================================
Order ID      : 123456789
Status        : FILLED
Executed Qty  : 0.010
Avg Price     : 60123.40
==================================================
✅ Order placed successfully.
```

## Logging

Every run appends to `logs/bot.log`, including:

- the outgoing order request (symbol, side, type, quantity, price)
- the raw API response
- any validation, API, or network errors

The file rotates at 1 MB (keeping 5 backups) so it won't grow unbounded
during repeated testing. Console output only shows INFO-level messages
and above, to keep the terminal readable; full DEBUG detail (raw
request/response payloads) goes to the log file.

## Error Handling

- **Invalid input** (bad symbol format, invalid side/type, missing price
  for LIMIT orders, non-numeric quantity/price) is caught in
  `bot/validators.py` before any network call is made, and reported with
  a clear message.
- **API errors** (e.g. insufficient testnet balance, invalid symbol,
  minimum notional not met) are caught from `BinanceAPIException` /
  `BinanceOrderException` and surfaced as a clean error message rather
  than a raw traceback.
- **Network errors** (timeouts, connection failures) are caught
  separately so it's clear whether an order failed due to Binance
  rejecting it or the request never reaching Binance at all.

## Known Quirk: SDK Init Pings Spot Testnet

`python-binance`'s `Client(..., testnet=True)` performs an internal
time-sync ping against `testnet.binance.vision` (the **Spot** testnet
host) during initialization, even though this app overrides `FUTURES_URL`
to point at `testnet.binancefuture.com` for actual order placement
afterward. This is normal SDK behavior, not a bug in this app — if your
network blocks `testnet.binance.vision` specifically, client setup will
fail with a connection error even though no futures order ever touches
that host. If you hit this, confirm both testnet hosts are reachable from
your network.

## Assumptions

- This targets **USDT-M Futures Testnet** specifically (not Spot Testnet,
  not Coin-M Futures).
- Only **MARKET** and **LIMIT** order types are required per the task; LIMIT
  orders are submitted with `timeInForce=GTC` (Good-Til-Cancelled) since
  the task didn't specify a different time-in-force policy.
- Quantity and price precision/step-size rules (`LOT_SIZE`, `PRICE_FILTER`)
  are enforced by Binance itself; this app does not pre-round values to a
  symbol's exact tick size, so orders with too many decimal places may be
  rejected by the API with a clear error message (visible in the log and
  console output).
- API credentials are supplied via environment variables rather than CLI
  flags or a config file, to avoid credentials leaking into shell history
  or version control.

## Running Your Own Test Orders (for log file deliverables)

To produce the "one MARKET order" and "one LIMIT order" log evidence:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 50000
```

Then check `logs/bot.log` for the corresponding entries.

## Possible Extensions (not implemented)

- Stop-Limit / OCO / TWAP order types
- Interactive CLI menu (e.g. via `questionary` or `rich`)
- A lightweight web UI

These were left out to keep the core submission focused and correct; happy
to discuss extending any of them further.
