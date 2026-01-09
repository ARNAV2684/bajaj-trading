# Bajaj Broking Trading API

A simulated stock trading REST API built with FastAPI, demonstrating enterprise-grade architecture patterns.

**Tech Stack:** Python 3.12 | FastAPI | Pydantic v2 | Docker

---

## Setup & Run Instructions

### Option 1: Docker (Recommended)
```bash
docker run -d -p 8000:8000 pranavanand443/bajaj-trading-api:latest
```

### Option 2: Local Setup
```bash
git clone https://github.com/arnav2712/bajaj-trading.git
cd bajaj-trading
pip install -r requirements.txt
python run.py
```

**API Documentation:** http://localhost:8000/docs

---

## API Details

| Resource | Method | Endpoint | Description |
|----------|--------|----------|-------------|
| **Instruments** | GET | `/api/v1/instruments` | List all tradable instruments |
| | GET | `/api/v1/instruments/{symbol}` | Get instrument by symbol |
| | GET | `/api/v1/instruments/exchange/{exchange}` | Filter by NSE/BSE |
| **Orders** | GET | `/api/v1/orders` | List all orders |
| | GET | `/api/v1/orders/{order_id}` | Get order details |
| | POST | `/api/v1/orders` | Place new order |
| | PUT | `/api/v1/orders/{order_id}` | Modify pending order |
| | DELETE | `/api/v1/orders/{order_id}` | Cancel order |
| **Trades** | GET | `/api/v1/trades` | List executed trades |
| | GET | `/api/v1/trades/{trade_id}` | Get trade details |
| | GET | `/api/v1/trades/order/{order_id}` | Trades for an order |
| **Portfolio** | GET | `/api/v1/portfolio/holdings` | View holdings |
| | GET | `/api/v1/portfolio/summary` | Portfolio P&L summary |

---

## Sample API Usage (cURL)

### Place a MARKET Order
```bash
curl -X POST "http://localhost:8000/api/v1/orders" \
  -H "Content-Type: application/json" \
  -d '{"symbol": "RELIANCE", "exchange": "NSE", "quantity": 10, "side": "BUY", "order_type": "MARKET"}'
```

**Response:**
```json
{
  "order_id": "ORD-1736401234-ABC12",
  "symbol": "RELIANCE",
  "exchange": "NSE",
  "quantity": 10,
  "side": "BUY",
  "order_type": "MARKET",
  "status": "EXECUTED",
  "executed_price": 2450.50
}
```

### Place a LIMIT Order
```bash
curl -X POST "http://localhost:8000/api/v1/orders" \
  -H "Content-Type: application/json" \
  -d '{"symbol": "TCS", "exchange": "NSE", "quantity": 5, "side": "SELL", "order_type": "LIMIT", "price": 3500.00}'
```

### Get Portfolio Holdings
```bash
curl -X GET "http://localhost:8000/api/v1/portfolio/holdings"
```

### Cancel an Order
```bash
curl -X DELETE "http://localhost:8000/api/v1/orders/ORD-1736401234-ABC12"
```

---

## Assumptions

| Area | Assumption |
|------|------------|
| **User** | Single mocked user (no authentication required) |
| **Storage** | In-memory storage (data resets on server restart) |
| **Market Orders** | Execute immediately at current LTP (Last Traded Price) |
| **Limit Orders** | Execute only if LTP meets the limit price condition |
| **Exchange Validation** | Orders rejected if symbol doesn't exist on specified exchange |
| **Order Modification** | Only PENDING orders can be modified or cancelled |
| **Trade Generation** | One trade per order (no partial fills) |

---

## Architecture & Code Quality

```
trading_api/
├── routers/        → API endpoints (instruments, orders, trades, portfolio)
├── services/       → Business logic & validation
├── repositories/   → Data access layer (in-memory)
├── models/         → Pydantic request/response models
├── enums/          → OrderType, OrderSide, OrderStatus enums
└── exceptions/     → Custom error handlers
```

**Design Patterns:**
- **Repository Pattern** - Abstracts data persistence
- **Service Layer** - Encapsulates business logic
- **Dependency Injection** - Loose coupling via FastAPI DI

---

## Error Handling

| Scenario | HTTP Code | Response |
|----------|-----------|----------|
| Symbol not found | 404 | `{"detail": "Instrument not found: XYZ"}` |
| Invalid exchange for symbol | 400 | `{"detail": "MARUTI is not available on NSE"}` |
| Order not found | 404 | `{"detail": "Order not found: ORD123"}` |
| Cancel executed order | 400 | `{"detail": "Cannot cancel order with status EXECUTED"}` |
| Limit order without price | 422 | `{"detail": "Price required for LIMIT orders"}` |

---

## Testing

```bash
pytest                    # Run all 29 tests
pytest -v                 # Verbose output
pytest --cov=trading_api  # With coverage
```

---

## Author

**Arnav** - [GitHub](https://github.com/arnav2712) | [Docker Hub](https://hub.docker.com/u/arnav2712)
