# LumiBot AI & Algorithmic Trading Strategies

**Open-source Python trading bots built with [LumiBot](https://github.com/Lumiwealth/lumibot)** covering AI trading agents, stocks, options, crypto, futures, and prediction markets. Backtest locally with Alpaca or Interactive Brokers, or run them live in the cloud with zero server setup on **[BotSpot](https://botspot.trade/)**.

[![Star LumiBot on GitHub](https://img.shields.io/github/stars/Lumiwealth/lumibot?style=for-the-badge&logo=github&label=Star%20LumiBot)](https://github.com/Lumiwealth/lumibot)
[![Browse BotSpot Marketplace](https://img.shields.io/badge/BotSpot%20Marketplace-Follow%20%26%20Clone%20Live%20Bots-10b981?style=for-the-badge)](https://botspot.trade/marketplace)
[![Join AI Trading Courses](https://img.shields.io/badge/BotSpot%20Courses-Learn%20to%20Build%20AI%20Bots-2563eb?style=for-the-badge)](https://botspot.trade/courses)

---

## Run Live or Learn How to Build These Bots

- **Follow Live Trades & Clone in 1 Click ([BotSpot Marketplace](https://botspot.trade/marketplace)):** Watch real-time equity curves, positions, filled orders, and AI reasoning for these strategies, or deploy your own copy without managing cloud servers, Docker, or cron jobs.
- **Want to Learn How to Build AI Trading Bots? ([BotSpot Courses & AI Trading Bootcamp](https://botspot.trade/courses)):** Step-by-step live classes and hands-on courses teaching how to design, backtest, evaluate, and run profitable Python and AI trading strategies with LumiBot and BotSpot.
- **Support Open-Source Quant Tools:** If these examples help you, please **[star Lumiwealth/lumibot on GitHub](https://github.com/Lumiwealth/lumibot)** so more traders can discover the framework.

---

## AI Trading Agent Strategies (~65 to 105 Lines of Clean Python)

Every AI strategy below uses LumiBot's built-in multi-agent framework (`self.agents.create(...)`, `self.agents.decide(...)`, MCP tools, and broker-native market data) with short, readable code you can customize in minutes.

| Strategy | Asset Class | What It Does | Live on BotSpot |
| :--- | :--- | :--- | :--- |
| **[AI Nancy Pelosi Copy Bot](strategies/ai_nancy_pelosi_copy_bot.py)** | Stocks + Optional Call Options | Reads official U.S. House Clerk annual & PTR filings to reconstruct Nancy Pelosi's disclosed holdings and mirrors stocks (or stocks + call options) daily. | [View on Marketplace](https://botspot.trade/marketplace) |
| **[AI Diamonds in the Rough](strategies/ai_diamonds_in_the_rough.py)** | US Stocks (Small, Mid & Large Cap) | Searches the entire US stock market (no hardcoded ticker list) for beaten-down turnaround stocks with real catalysts and builds a diversified 5 to 10 stock portfolio capped at 20% per name. | [View on Marketplace](https://botspot.trade/marketplace) |
| **[AI Weekly Investor Views via vidIQ](strategies/ai_weekly_investor_views_vidiq.py)** | Stocks + ETFs | Uses the vidIQ YouTube MCP each week to analyze recent interviews from top macro & equity investors (Dalio, Ackman, Druckenmiller, Tepper, Buffett, and more) and mirrors their highest-conviction ideas across 4 to 8 holdings. | [View on Marketplace](https://botspot.trade/marketplace) |
| **[AI Model Arena (GPT-6.2 Sol / Gemini 4 Neon / Claude Opus 5.5 / Grok 4.7)](strategies/ai_model_arena.py)** | Multi-Asset (Stocks, ETFs, Options, Crypto) | Identical ~60-line open-ended prompt that pits frontier AI models head-to-head on identical accounts with full asset-class freedom. | [View on Marketplace](https://botspot.trade/marketplace) |
| **[AI Kalshi Prediction-Market Bot (24/7)](strategies/ai_kalshi_prediction_bot.py)** | Prediction Markets (Kalshi) | Uses LumiBot's built-in `prediction_*` tools to scan open Kalshi markets around the clock, compare implied probabilities against live news, and place risk-capped YES/NO orders. | [View on Marketplace](https://botspot.trade/marketplace) |
| **[AI Fast Decision Crypto & Futures Bot (24/7)](strategies/ai_fast_decision_crypto_futures_bot.py)** | Crypto (Alpaca) + Futures (TopstepX) | Calls sub-second decision models (`self.agents.decide()` with OpenAI `gpt-6-luna` or Google `gemini-decision-1`) every 5 minutes to score momentum and trade 24/7. | [View on Marketplace](https://botspot.trade/marketplace) |

---

## Classic Algorithmic Trading Strategies

| Strategy | Asset Class | Description | Run in Cloud |
| :--- | :--- | :--- | :--- |
| [Stock Buy and Hold](strategies/stock_buy_and_hold.py) | Stocks | Simple buy-and-hold portfolio allocation | [Deploy on BotSpot](https://botspot.trade/marketplace) |
| [SMA Crossover](strategies/sma_crossover.py) | Stocks | Classic moving average crossover trend strategy | [Deploy on BotSpot](https://botspot.trade/marketplace) |
| [Stock Momentum](strategies/stock_momentum.py) | Stocks | Relative momentum rotation across equities | [Deploy on BotSpot](https://botspot.trade/marketplace) |
| [Classic 60/40](strategies/classic_60_40.py) | Stocks + Bonds | Traditional 60% equities / 40% bonds periodic rebalancer | [Deploy on BotSpot](https://botspot.trade/marketplace) |
| [Crypto 50/50](strategies/crypto_50_50.py) | Crypto | Equal-weight Bitcoin and Ethereum rebalancer | [Deploy on BotSpot](https://botspot.trade/marketplace) |
| [Options Strangle](strategies/options_strangle.py) | Options | Short options strangle for systematic premium collection | [Deploy on BotSpot](https://botspot.trade/marketplace) |
| [Drift Rebalancer](strategies/drift_rebalancer.py) | Multi-Asset | Automatically rebalances when portfolio weights drift past bands | [Deploy on BotSpot](https://botspot.trade/marketplace) |
| [Weekly Investor Views via vidIQ (Full Package)](strategies/weekly_investor_views_vidiq/) | Stocks + ETFs | Extended packaged version with leveraged-ETF controls and explicit risk limits | [Deploy on BotSpot](https://botspot.trade/marketplace) |

---

## Quick Start (Run Locally with Alpaca or Interactive Brokers)

```bash
pip install lumibot

# Run any classic or AI trading strategy locally
python strategies/ai_nancy_pelosi_copy_bot.py
```

Prefer **zero setup, automated paper/live hosting, built-in AI credits, and Approve-Before-Trade safety**?
1. **[Explore & clone live bots on BotSpot Marketplace](https://botspot.trade/marketplace)**
2. **[Learn to build your own AI trading bots in BotSpot Courses](https://botspot.trade/courses)**

---

## How to Contribute

We welcome community Python and AI trading strategies:

1. Fork this repository and add your strategy under `strategies/`.
2. Keep the strategy short, readable, and well-documented with its asset class, broker/data source, and expected behavior.
3. Verify it parses and runs cleanly (`pytest`), then open a pull request.

## Resources

- **[LumiBot GitHub (Star the Repo)](https://github.com/Lumiwealth/lumibot)**
- **[LumiBot Documentation](https://lumibot.lumiwealth.com/)**
- **[BotSpot Marketplace (Live Bots & One-Click Clone)](https://botspot.trade/marketplace)**
- **[BotSpot Courses & AI Trading Bootcamp](https://botspot.trade/courses)**
- **[Discord Community](https://discord.gg/TmMsJCKY3T)**

## License

MIT
