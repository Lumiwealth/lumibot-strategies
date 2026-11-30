"""Weekly Investor Views via vidIQ.

Once a week, a research agent uses the vidIQ YouTube MCP to check what top
investors (Ray Dalio, Bill Ackman, Stan Druckenmiller, Chris Camillo, Peter
Thiel, Paul Tudor Jones, David Einhorn, Howard Marks, Warren Buffett, David
Tepper) are buying or recommending in recent interviews, and a trading agent
mirrors their highest-conviction ideas across stocks or ETFs.
"""

from lumibot.components.agents import MCPServer
from lumibot.strategies import Strategy


class WeeklyInvestorViewsVidIQStrategy(Strategy):
    parameters = {
        "model": "openai/gpt-6-luna",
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
                "transcripts to verify actual investable stocks, ETFs, or themes they are buying or bullish on. "
                "Return 4 to 8 concrete ticker ideas with who said it, video date, and bullish thesis. "
                "Do not trade."
            ),
        )
        self.agents.create(
            name="trader",
            model=model,
            allow_trading=True,
            system_prompt=(
                "Build a diversified portfolio mirroring the highest-conviction investable ideas from the "
                "vidIQ research (stocks, ETFs, or leveraged ETFs only if an investor explicitly favors that "
                "exposure). Invest ~95% of available equity across 4 to 8 positions (max 25% per ticker), "
                "selling outdated holdings first when weekly views shift. Never leave most of the account in "
                "idle cash when valid ideas exist, never short, and never exceed available cash."
            ),
        )

    def on_trading_iteration(self):
        now = self.get_datetime()
        week_key = f"{now.isocalendar().year}-W{now.isocalendar().week:02d}"
        if self.vars.get("last_week_key") == week_key:
            return
        # Run on Mondays, or immediately on first launch if no positions yet.
        if now.weekday() != 0 and self.vars.get("last_week_key") is not None:
            return
        research = self.agents["researcher"].run(
            task_prompt="Research what top investors are buying right now on YouTube via vidIQ.",
            context={"previous_research": self.vars.get("last_research", "none yet")},
        )
        self.vars.set("last_research", research.summary)
        self.agents["trader"].run(
            task_prompt="Rebalance the portfolio to mirror this week's top investor ideas.",
            context={"research": research.summary},
        )
        self.vars.set("last_week_key", week_key)


if __name__ == "__main__":
    from lumibot.credentials import IS_BACKTESTING

    if IS_BACKTESTING:
        from lumibot.backtesting import YahooDataBacktesting

        WeeklyInvestorViewsVidIQStrategy.backtest(YahooDataBacktesting)
    else:
        WeeklyInvestorViewsVidIQStrategy().run_live()
