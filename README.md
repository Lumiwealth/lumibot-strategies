# Lumibot Community Strategies

A collection of trading strategies for [Lumibot](https://github.com/Lumiwealth/lumibot). Browse, fork, backtest, and share your own.

## Strategies

> **Follow live trades & deploy in one click on [BotSpot Marketplace](https://botspot.trade/marketplace):** Every AI strategy below runs live on BotSpot with transparent performance, positions, filled trades, and reasoning. Browse, clone, or run them without managing servers or API keys at [botspot.trade/marketplace](https://botspot.trade/marketplace).

| Strategy | Asset Class | BotSpot Marketplace | Description |
|----------|------------|---------------------|-------------|
| [Stock Buy and Hold](strategies/stock_buy_and_hold.py) | Stocks | [Browse Marketplace](https://botspot.trade/marketplace) | Simple buy-and-hold with portfolio allocation |
| [SMA Crossover](strategies/sma_crossover.py) | Stocks | [Browse Marketplace](https://botspot.trade/marketplace) | Classic moving average crossover signal |
| [Stock Momentum](strategies/stock_momentum.py) | Stocks | [Browse Marketplace](https://botspot.trade/marketplace) | Momentum rotation across a stock universe |
| [Classic 60/40](strategies/classic_60_40.py) | Stocks + Bonds | [Browse Marketplace](https://botspot.trade/marketplace) | Traditional 60% stocks, 40% bonds with rebalancing |
| [Crypto 50/50](strategies/crypto_50_50.py) | Crypto | [Browse Marketplace](https://botspot.trade/marketplace) | Equal-weight Bitcoin and Ethereum |
| [Options Strangle](strategies/options_strangle.py) | Options | [Browse Marketplace](https://botspot.trade/marketplace) | Short strangle strategy for premium collection |
| [Drift Rebalancer](strategies/drift_rebalancer.py) | Multi-Asset | [Browse Marketplace](https://botspot.trade/marketplace) | Rebalance portfolio when drift exceeds threshold |
| [Weekly Investor Views via vidIQ](strategies/weekly_investor_views_vidiq/) | Stocks + ETFs | [Run on BotSpot](https://botspot.trade/marketplace) | Weekly AI research and a sole trader; supported leveraged ETFs and explicit risk limits |
| [AI Nancy Pelosi Copy Bot](strategies/ai_nancy_pelosi_copy_bot.py) | Stocks + Options | [Run on BotSpot](https://botspot.trade/marketplace) | Mirrors Nancy Pelosi's publicly disclosed House Clerk portfolio (stocks only or stocks + call options) |
| [AI Diamonds in the Rough](strategies/ai_diamonds_in_the_rough.py) | Stocks | [Run on BotSpot](https://botspot.trade/marketplace) | Hybrid Python turnaround screener + AI research/trading agents building a diversified 5 to 10 stock turnaround portfolio |
| [AI Weekly Investor Views via vidIQ](strategies/ai_weekly_investor_views_vidiq.py) | Stocks + ETFs | [Run on BotSpot](https://botspot.trade/marketplace) | Short, open-ended weekly AI bot using vidIQ YouTube MCP to mirror top investor interviews across 4 to 8 holdings |
| [AI Model Arena (Sol / Neon / Opus / Grok)](strategies/ai_model_arena.py) | Multi-Asset | [Run on BotSpot](https://botspot.trade/marketplace) | Identical short prompt for comparing frontier models head-to-head across stocks, ETFs, options, and crypto |
| [AI Kalshi Prediction Bot](strategies/ai_kalshi_prediction_bot.py) | Prediction Markets | [Run on BotSpot](https://botspot.trade/marketplace) | 24/7 AI bot using LumiBot prediction-market tools to find and trade mispriced Kalshi contracts |
| [AI Fast Decision Crypto & Futures Bot](strategies/ai_fast_decision_crypto_futures_bot.py) | Crypto + Futures | [Run on BotSpot](https://botspot.trade/marketplace) | Sub-second 24/7 bot using LumiBot self.agents.decide() with OpenAI or Gemini Decision models |

## Quick Start

```bash
pip install lumibot

# Run any strategy
python strategies/sma_crossover.py
```

## How to Contribute

We welcome community strategies! To submit yours:

1. Fork this repo
2. Add your strategy to the `strategies/` folder
3. Include a docstring with:
   - Strategy description (1-2 sentences)
   - Asset class (stocks, options, crypto, futures, forex)
   - Required data source (Yahoo is free, or specify ThetaData/Polygon/etc.)
   - Expected behavior (what it buys/sells and why)
4. Make sure it runs with `python strategies/your_strategy.py`
5. Open a pull request

### Strategy Template

```python
"""
My Strategy Name

Asset class: Stocks
Data source: Yahoo Finance (free)
Description: Brief description of what this strategy does.
"""

from datetime import datetime
from lumibot.strategies import Strategy
from lumibot.backtesting import YahooDataBacktesting

class MyStrategy(Strategy):
    parameters = {}

    def initialize(self):
        self.sleeptime = "1D"

    def on_trading_iteration(self):
        # Your strategy logic here
        pass

if __name__ == "__main__":
    MyStrategy.backtest(
        YahooDataBacktesting,
        datetime(2023, 1, 1),
        datetime(2024, 1, 1),
    )
```

## Resources

- [Lumibot Documentation](https://lumibot.lumiwealth.com/)
- [Lumibot GitHub](https://github.com/Lumiwealth/lumibot)
- [BotSpot Platform](https://botspot.trade/) (deploy strategies with AI, no code required)
- [Discord Community](https://discord.gg/TmMsJCKY3T)

## License

MIT
