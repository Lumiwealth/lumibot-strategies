"""Nancy Pelosi Copy Trading Bot.

Mirrors Nancy Pelosi's publicly disclosed household portfolio from official U.S.
House Clerk filings. Set options_share=0.0 for stocks only, or 0.2 to also copy
her call options (same underlying and expiration, sized to your account).

Follow live trades, performance, and one-click clone on BotSpot Marketplace:
https://botspot.trade/marketplace

Want to learn how to build and deploy AI trading bots like this?
Join the AI Trading Bootcamp & Courses on BotSpot:
https://botspot.trade/courses
"""

from lumibot.strategies import Strategy


class NancyPelosiCopyTradingBot(Strategy):
    parameters = {
        "model": "openai/gpt-6-luna",
        "options_share": 0.0,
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
                "Reconstruct Nancy Pelosi's current publicly disclosed listed stock and call option holdings "
                "from the official U.S. House Clerk archive. Read yearly XML indexes at "
                "https://disclosures-clerk.house.gov/public_disc/financial-pdfs/<year>FD.zip (this year and "
                "prior year). For FilingType 'O' or 'A' (annual report), read "
                "https://disclosures-clerk.house.gov/public_disc/financial-pdfs/<Year>/<DocID>.pdf; for "
                "FilingType 'P' (PTR trade report), read "
                "https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/<Year>/<DocID>.pdf. Start from her "
                "newest annual report filed before today, then apply all later PTR filings before today. Read "
                "every continuation chunk of each PDF until complete. If your last answer is provided, update "
                "it with newer filings only. Skip expired options, funds, bonds, real estate, and private "
                "companies. Because House disclosures use dollar brackets (for example $1,000,001-$5,000,000), "
                "ALWAYS assign a numeric midpoint to every active stock ($3,000,000 for $1M-$5M; $50,000,000 for "
                "Over $50M; $250,000 default if a row's bracket is missing or unclear; add/subtract PTR midpoints), "
                "sum them, and output a concrete target weight % for every active stock (and if options_share > 0, "
                "each active call option's ticker, strike, expiration, and midpoint weight) summing to 100%. "
                "Approximate bracket weights are required so the trader can invest. Never use filings after today. Do not trade."
            ),
        )
        self.agents.create(
            name="trader",
            model=model,
            allow_trading=True,
            system_prompt=(
                "Mirror the researched portfolio inside available cash. If options_share is 0, invest 95% of "
                "account equity across her stocks in proportion to their target weights (or equal-weight the "
                "listed active stock tickers if any weights are incomplete). If options_share > 0, allocate "
                "options_share to her active call options (matching underlying and expiration; use her strike "
                "if one contract fits, else nearest higher liquid strike) and the rest to her stocks. Size "
                "orders from market_last_prices (or market_quotes when available), sell positions no longer "
                "held first, skip tiny trades within 2 percentage points of target, use batch orders when "
                "helpful, never sit in 100% cash when active tickers are identified, never short, and never "
                "exceed available cash."
            ),
        )

    def on_trading_iteration(self):
        research = self.agents["researcher"].run(
            task_prompt="What does Nancy Pelosi own today?",
            context={
                "your_last_answer": self.vars.get("last_research", "none yet"),
                "options_share": self.parameters["options_share"],
            },
        )
        self.vars.set("last_research", research.summary)
        self.agents["trader"].run(
            task_prompt="Rebalance the account to mirror the research.",
            context={
                "research": research.summary,
                "options_share": self.parameters["options_share"],
            },
        )


if __name__ == "__main__":
    from lumibot.credentials import IS_BACKTESTING

    if IS_BACKTESTING:
        from lumibot.backtesting import AlpacaBacktesting

        NancyPelosiCopyTradingBot.backtest(AlpacaBacktesting)
    else:
        NancyPelosiCopyTradingBot().run_live()
