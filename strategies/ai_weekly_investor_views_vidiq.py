"""Weekly Investor Views via vidIQ.

Once a week, a research agent uses the vidIQ YouTube MCP to check what top
investors (Ray Dalio, Bill Ackman, Stan Druckenmiller, Chris Camillo, Peter
Thiel, Paul Tudor Jones, David Einhorn, Howard Marks, Warren Buffett, David
Tepper) are buying or recommending in recent interviews, and a trading + risk
agent mirrors their highest-conviction ideas in a diversified 4 to 8 holding
portfolio.

Follow live trades, performance, and one-click clone on BotSpot Marketplace:
https://botspot.trade/marketplace

Want to learn how to build and deploy AI trading bots like this?
Join the AI Trading Bootcamp & Courses on BotSpot:
https://botspot.trade/courses
"""

from lumibot.components.agents import MCPServer
from lumibot.credentials import IS_BACKTESTING
from lumibot.entities import Asset, TradingFee
from lumibot.strategies import Strategy
from lumibot.traders import Trader


class WeeklyInvestorViewsVidIQStrategy(Strategy):
    parameters = {
        "model": "openai/gpt-6-luna",
        "min_positions": 4,
        "max_positions": 8,
        "max_etf_weight_pct": 25.0,
        "max_stock_weight_pct": 15.0,
    }

    def initialize(self):
        self.sleeptime = "1D"
        model = self.parameters["model"]
        vidiq = MCPServer(
            name="vidiq",
            transport="streamable_http",
            url="https://mcp.vidiq.com/mcp",
            auth_token_env="VIDIQ_API_KEY",
            exposed_tools=["vidiq_balance", "vidiq_youtube_search", "vidiq_video_transcript"],
        )
        self.agents.create(
            name="researcher",
            model=model,
            allow_trading=False,
            allow_network=True,
            mcp_servers=[vidiq],
            system_prompt=(
                "Use vidiq_youtube_search and vidiq_video_transcript to find recent interviews (last 30 days, "
                "published before today) from top investors: Ray Dalio, Bill Ackman, Stan Druckenmiller, "
                "Chris Camillo, Peter Thiel, Paul Tudor Jones, David Einhorn, Howard Marks, Warren Buffett, "
                "and David Tepper. Run at most 6 focused searches (one investor per query) and read up to 4 "
                "transcripts to verify actual investable stocks, ETFs, or macro themes they are buying or "
                "bullish on. Return 5 to 10 concrete, diversified ticker ideas across multiple themes and "
                "asset sleeves (never just 1 or 2 names) with who said it, video date, and bullish thesis. "
                "Do not trade."
            ),
        )
        self.agents.create(
            name="trader",
            model=model,
            allow_trading=True,
            system_prompt=(
                "Act as portfolio trader and risk manager mirroring the highest-conviction investable ideas "
                "from the vidIQ research (stocks, ETFs, or leveraged ETFs only if an investor explicitly "
                "favors that exposure). Maintain a DIVERSIFIED portfolio of 4 to 8 holdings (at least "
                "min_positions distinct tickers across themes; never concentrate into 1 or 2 names). Cap "
                "individual stocks at max_stock_weight_pct (default 15%) and broad/sector ETFs at "
                "max_etf_weight_pct (default 25%). Invest ~95% of available equity, selling outdated "
                "holdings first when weekly views shift. Never leave most of the account in idle cash when "
                "valid ideas exist, never short, and never exceed available cash."
            ),
        )

    def on_trading_iteration(self):
        now = self.get_datetime()
        week_key = f"{now.isocalendar().year}-W{now.isocalendar().week:02d}"
        if self.vars.get("last_week_key") == week_key:
            return
        if now.weekday() != 0 and self.vars.get("last_week_key") is not None:
            return
        research = self.agents["researcher"].run(
            task_prompt="Research what top investors are buying right now on YouTube via vidIQ.",
            context={"previous_research": self.vars.get("last_research", "none yet")},
        )
        self.vars.set("last_research", research.summary)
        self.agents["trader"].run(
            task_prompt="Rebalance into a diversified 4 to 8 holding portfolio mirroring this week's top investor ideas.",
            context={
                "research": research.summary,
                "min_positions": self.parameters["min_positions"],
                "max_positions": self.parameters["max_positions"],
                "max_etf_weight_pct": self.parameters["max_etf_weight_pct"],
                "max_stock_weight_pct": self.parameters["max_stock_weight_pct"],
            },
        )
        self.vars.set("last_week_key", week_key)


if __name__ == "__main__":
    quote_asset = Asset("USD", Asset.AssetType.FOREX)
    if IS_BACKTESTING:
        fee = TradingFee(percent_fee=0.001)
        WeeklyInvestorViewsVidIQStrategy.backtest(
            datasource_class=None,
            benchmark_asset=Asset("SPY", Asset.AssetType.STOCK),
            buy_trading_fees=[fee],
            sell_trading_fees=[fee],
            quote_asset=quote_asset,
            parameters=WeeklyInvestorViewsVidIQStrategy.parameters,
        )
    else:
        trader = Trader()
        trader.add_strategy(
            WeeklyInvestorViewsVidIQStrategy(
                quote_asset=quote_asset,
                parameters=WeeklyInvestorViewsVidIQStrategy.parameters,
            )
        )
        trader.run_all()
