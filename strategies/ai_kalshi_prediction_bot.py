"""Kalshi AI Prediction-Market Bot (24/7 After-Hours Live Demo).

Uses LumiBot's built-in prediction-market agent tools (prediction_discover_markets,
prediction_get_market, prediction_quote, prediction_submit_order) to compare live
news and fundamentals against Kalshi implied probabilities and place small,
risk-capped bets on mispriced events. Trades 24/7 including 7:00 PM ET live class.

Follow live trades, performance, and one-click clone on BotSpot Marketplace:
https://botspot.trade/marketplace

Want to learn how to build and deploy AI trading bots like this?
Join the AI Trading Bootcamp & Courses on BotSpot:
https://botspot.trade/courses
"""

from lumibot.credentials import IS_BACKTESTING
from lumibot.entities import Asset
from lumibot.strategies import Strategy
from lumibot.traders import Trader


class KalshiAIPredictionBot(Strategy):
    parameters = {
        "model": "openai/gpt-6-luna",
        "max_bet_usd": 10.0,
        "max_open_markets": 3,
    }

    def initialize(self):
        self.sleeptime = "30M"
        self.market = "24/7"
        model = self.parameters["model"]
        self.agents.create(
            name="researcher",
            model=model,
            allow_trading=False,
            allow_network=True,
            system_prompt=(
                "Discover liquid, open Kalshi prediction markets using prediction_discover_markets and "
                "prediction_get_market (focus on near-term macro, Fed, weather, finance, or sports events "
                "with tight spreads and clear resolution rules). Compare each market's implied YES/NO "
                "probability against current news and public data. Return the top 1 to 3 mispriced markets "
                "with exact ticker, side (YES or NO), current price, estimated true probability, edge %, "
                "and a 2-sentence thesis. Do not trade."
            ),
        )
        self.agents.create(
            name="trader",
            model=model,
            allow_trading=True,
            system_prompt=(
                "Execute disciplined, risk-capped prediction-market trades on Kalshi using prediction_quote "
                "and prediction_submit_order. Spend at most max_bet_usd per market and hold at most "
                "max_open_markets concurrent positions. Only buy contracts where the quoted ask offers a "
                "clear positive edge (at least 8 percentage points better than estimated probability) and "
                "never exceed available cash. Take profits or exit if an existing position's edge disappears."
            ),
        )

    def on_trading_iteration(self):
        research = self.agents["researcher"].run(
            task_prompt="Find the best mispriced open Kalshi prediction markets right now.",
            context={
                "previous_notes": self.vars.get("last_notes", "none yet"),
                "max_open_markets": self.parameters["max_open_markets"],
            },
        )
        self.vars.set("last_notes", research.summary)
        self.agents["trader"].run(
            task_prompt="Review quotes and place risk-capped Kalshi orders for the best edges.",
            context={
                "research": research.summary,
                "max_bet_usd": self.parameters["max_bet_usd"],
                "max_open_markets": self.parameters["max_open_markets"],
            },
        )


if __name__ == "__main__":
    quote_asset = Asset("USD", Asset.AssetType.FOREX)
    if IS_BACKTESTING:
        KalshiAIPredictionBot.backtest(
            datasource_class=None,
            quote_asset=quote_asset,
            parameters=KalshiAIPredictionBot.parameters,
        )
    else:
        trader = Trader()
        trader.add_strategy(
            KalshiAIPredictionBot(
                quote_asset=quote_asset,
                parameters=KalshiAIPredictionBot.parameters,
            )
        )
        trader.run_all()
