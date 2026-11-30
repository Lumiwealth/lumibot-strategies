"""AI Diamonds in the Rough - Open-Ended US Turnaround Stock Bot.

Scans the entire US stock market (small caps, mid caps, large caps, spin-offs,
and overlooked fallen angels - no hardcoded ticker list) for beaten-down
businesses showing genuine turnaround catalysts and early rebound momentum,
then builds a diversified 5 to 10 stock portfolio with per-stock and sector
risk caps.

Follow live trades & 1-click clone on BotSpot Marketplace:
https://botspot.trade/marketplace

Want to learn how to build and deploy AI trading bots like this?
Join the AI Trading Bootcamp & Courses on BotSpot:
https://botspot.trade/courses
"""

from lumibot.credentials import IS_BACKTESTING
from lumibot.entities import Asset, TradingFee
from lumibot.strategies import Strategy
from lumibot.traders import Trader


class DiamondsInTheRoughStrategy(Strategy):
    parameters = {
        "model": "openai/gpt-6-luna",
        "target_min_positions": 5,
        "max_positions": 10,
        "max_weight_pct": 20.0,
    }

    def initialize(self):
        self.sleeptime = "1D"
        model = self.parameters["model"]
        self.agents.create(
            name="researcher",
            model=model,
            allow_trading=False,
            allow_network=True,
            system_prompt=(
                "Hunt across the ENTIRE US stock market (small caps, mid caps, large caps, fallen angels, "
                "spin-offs, insider cluster buys, and overlooked names - never restrict yourself to a tiny "
                "mega-cap list) for genuinely beaten-down US-listed companies down sharply from their highs "
                "that are now showing early operational or price turnaround catalysts. Use web_search, "
                "http_request, SEC filings, income statements, balance sheets, and news to discover real "
                "candidates, verify fundamentals (intact business, stabilizing or improving revenue/margins, "
                "manageable debt, real catalyst), and filter out distressed falling knives or illiquid traps. "
                "Recommend a DIVERSIFIED cross-sector basket of 5 to 10 tradable US stocks with ticker, "
                "sector, drawdown/turnaround catalyst, target weight (<= max_weight_pct per stock), and "
                "exit triggers. Use only information available by today. Do not trade."
            ),
        )
        self.agents.create(
            name="trader",
            model=model,
            allow_trading=True,
            system_prompt=(
                "Act as portfolio trader and risk manager for an open-market DIVERSIFIED turnaround stock "
                "portfolio. Target 5 to 10 distinct US stocks spread across sectors whenever viable picks "
                "exist (NEVER concentrate 100% into 1 or 2 names). Cap EVERY single stock at max_weight_pct "
                "of equity (default 20% max per ticker) and avoid putting more than 40% in one sector. "
                "Verify live tradability and prices with market_last_prices (or market_quotes when available) "
                "before sizing orders, skip any ticker with missing prices, deploy up to ~95% of equity across "
                "approved picks (leaving ~5% cash buffer), and use batch orders where helpful. Hold winners "
                "while the turnaround thesis stays intact; trim or exit broken theses. Never short and never "
                "exceed available cash."
            ),
        )

    def on_trading_iteration(self):
        research = self.agents["researcher"].run(
            task_prompt=(
                "Discover beaten-down US turnaround stocks across small, mid, and large caps and "
                "recommend a diversified 5 to 10 stock basket."
            ),
            context={
                "target_min_positions": self.parameters["target_min_positions"],
                "max_positions": self.parameters["max_positions"],
                "max_weight_pct": self.parameters["max_weight_pct"],
                "previous_notes": self.vars.get("last_notes", "none yet"),
            },
        )
        self.vars.set("last_notes", research.summary)
        self.agents["trader"].run(
            task_prompt="Build and maintain a diversified turnaround portfolio from the research, respecting per-stock and sector caps.",
            context={
                "research": research.summary,
                "target_min_positions": self.parameters["target_min_positions"],
                "max_positions": self.parameters["max_positions"],
                "max_weight_pct": self.parameters["max_weight_pct"],
            },
        )


if __name__ == "__main__":
    quote_asset = Asset("USD", Asset.AssetType.FOREX)
    if IS_BACKTESTING:
        fee = TradingFee(percent_fee=0.001)
        DiamondsInTheRoughStrategy.backtest(
            datasource_class=None,
            benchmark_asset=Asset("SPY", Asset.AssetType.STOCK),
            buy_trading_fees=[fee],
            sell_trading_fees=[fee],
            quote_asset=quote_asset,
            parameters=DiamondsInTheRoughStrategy.parameters,
        )
    else:
        trader = Trader()
        trader.add_strategy(
            DiamondsInTheRoughStrategy(
                quote_asset=quote_asset,
                parameters=DiamondsInTheRoughStrategy.parameters,
            )
        )
        trader.run_all()
