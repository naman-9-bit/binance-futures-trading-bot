# 🚀 Binance Futures Trading Bot (Testnet) - Enhanced Edition

A **professional-grade** Python CLI application for placing orders on Binance Futures Testnet with clean architecture, comprehensive logging, robust error handling, and **advanced order types**.

---

## ✨ Features

### Core Features
- ✅ **Order Types**: MARKET, LIMIT, STOP_MARKET, **STOP_LIMIT**, **OCO**
- ✅ **Order Sides**: BUY and SELL
- ✅ **Dual CLI Modes**: 
  - Command-line arguments (fast)
  - Interactive menu (user-friendly)
- ✅ **Input Validation**: Comprehensive validation for all parameters
- ✅ **Logging**: Structured logging to both file and console with color support
- ✅ **Error Handling**: Graceful handling of API errors, network issues, and invalid inputs
- ✅ **Clean Architecture**: Separated concerns (client, orders, validators, CLI)
- ✅ **Professional Output**: Colored console output with detailed order summaries

### Bonus Features Implemented
- ✅ **STOP_LIMIT Orders**: Advanced stop-loss with limit price control
- ✅ **OCO Orders**: One-Cancels-Other for simultaneous take-profit and stop-loss
- ✅ **Enhanced CLI UX**: Interactive menu with prompts, validation messages, and current price display
- ✅ **Real-time Price Check**: View current market prices before placing orders
- ✅ **Account Dashboard**: View balance and trading permissions

## ⚠️ Known Limitations

### STOP_MARKET Orders on Binance Futures Testnet

Binance Futures API requires STOP_MARKET and conditional orders to use the Algo Order API endpoints (`/fapi/v1/algo/futures/newOrderVp`) instead of the standard order endpoint.

**Error encountered:**

---

## 📋 Requirements

- Python 3.8+
- Binance Futures Testnet account
- API credentials from testnet

---

## 🛠️ Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd trading_bot