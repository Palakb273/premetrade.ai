# 🤖 Binance Futures Testnet Trading Bot

A clean, well-structured Python CLI trading bot for placing orders on the [Binance Futures Testnet](https://testnet.binancefuture.com) (USDT-M).

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper (auth, signing, HTTP)
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation layer
│   └── logging_config.py  # Logging setup (file + console)
├── logs/
│   └── trading_bot_YYYYMMDD.log   # Auto-created on first run
├── cli.py                 # CLI entry point (argparse)
├── .env.example           # Template for API credentials
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup

### 1. Clone the repository
```bash
git clone https://github.com/your-username/trading-bot.git
cd trading-bot
```

### 2. Create a virtual environment
```bash
python3 -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Get Binance Futures Testnet credentials
1. Go to [testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Sign in with your GitHub account
3. Navigate to **API Key** section and generate credentials

### 5. Configure credentials
```bash
cp .env.example .env
```
Edit `.env` and fill in your keys:
```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

---

## 🚀 How to Run

### Market Order (BUY)
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Market Order (SELL)
```bash
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.1
```

### Limit Order (BUY)
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 40000
```

### Limit Order (SELL)
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000
```

### Stop-Limit Order (BUY) ⭐ Bonus
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.01 --price 68000 --stop-price 67500
```

### View help
```bash
python cli.py --help
```

---

## 📋 CLI Arguments

| Argument | Required | Description |
|---|---|---|
| `--symbol` | ✅ Yes | Trading pair (e.g., `BTCUSDT`) |
| `--side` | ✅ Yes | `BUY` or `SELL` |
| `--type` | ✅ Yes | `MARKET`, `LIMIT`, or `STOP_LIMIT` |
| `--quantity` | ✅ Yes | Order quantity (e.g., `0.01`) |
| `--price` | For LIMIT/STOP_LIMIT | Limit price |
| `--stop-price` | For STOP_LIMIT | Stop trigger price |

---

## 📤 Sample Output

```
───────────────────────────────────────────────────────
  📋  ORDER REQUEST SUMMARY
───────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.01
───────────────────────────────────────────────────────

───────────────────────────────────────────────────────
  ✅  ORDER RESPONSE
───────────────────────────────────────────────────────
  Order ID     : 4751892341
  Status       : FILLED
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Orig Qty     : 0.01
  Executed Qty : 0.01
  Avg Price    : 42387.50
  Time in Force: GTC
  Update Time  : 1736936621843
───────────────────────────────────────────────────────

  🎉  Order placed successfully!
```

---

## 📝 Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log` automatically.

- **Console**: INFO level and above (clean, minimal)
- **File**: DEBUG level (full request/response detail)

Log entries include:
- All API requests with parameters
- Full API responses
- Validation outcomes
- Errors and exceptions

---

## ⚠️ Assumptions & Notes

- This bot targets **USDT-M Futures Testnet** only. Do **not** use real Binance credentials.
- `STOP_LIMIT` is mapped to Binance's `STOP` futures order type with a `stopPrice` trigger.
- Quantity precision must match the symbol's filter on Binance. For `BTCUSDT`, use `0.001` minimum.
- The bot uses `timeInForce=GTC` (Good Till Cancelled) for all LIMIT orders.
- Credentials are loaded from a `.env` file — never commit your `.env` to version control.

---

## 📦 Dependencies

```
requests==2.31.0
python-dotenv==1.0.0
```

Python 3.8+ required.
