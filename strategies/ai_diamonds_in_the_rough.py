"""Diamonds in the Rough (AI Turnaround Strategy).

Hybrid Python + AI strategy: Python screens liquid US stocks that fell sharply
from their highs and are now regaining upward momentum. A research agent checks
news, fundamentals, and insider/politician/13F signals for a real catalyst, and
a trading agent buys the best validated turnarounds and manages exits.
"""

from lumibot.strategies import Strategy

UNIVERSE = [
    "NVDA", "META", "AMD", "GOOGL", "AMZN", "NFLX", "CRM", "CRWD",
    "SHOP", "UBER", "PLTR", "COIN", "PYPL", "DIS", "NKE", "SBUX",
    "LULU", "TGT", "PFE", "BA", "INTC", "BABA", "SNOW", "SOFI",
]


class DiamondsInTheRoughStrategy(Strategy):
    parameters = {
        "model": "openai/gpt-6-luna",
        "min_drawdown_pct": 12.0,
        "max_positions": 4,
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
                "You investigate beaten-down US stocks showing early rebound momentum. For the shortlisted "
                "candidates (and any currently held stocks), check recent SEC filings, income statements, "
                "balance sheets, news, and any insider/politician/13F signals. Separate genuine comeback "
                "candidates (intact business, improving margins or revenue, reasonable balance sheet, early "
                "rebound momentum) from distressed falling knives. Always rank the shortlist and recommend "
                "the top 2 to 4 best turnaround buys with target weights and exit triggers (only recommend "
                "holding 100% cash if every shortlisted company is fundamentally distressed). Use only "
                "information available by today. Do not trade."
            ),
        )
        self.agents.create(
            name="trader",
            model=model,
            allow_trading=True,
            system_prompt=(
                "Manage a concentrated portfolio of up to max_positions turnaround stocks from the research "
                "packet. Size orders using market_last_prices (or market_quotes when available) and deploy "
                "~95% of equity across the approved picks (max 35% per stock, leaving ~5% cash buffer). Hold "
                "winners while the rebound thesis stays intact; trim or exit any holding whose catalyst fails "
                "or momentum breaks down. Never sit in 100% cash when approved buys exist, never short, and "
                "never spend more cash than available."
            ),
        )

    def _screen_turnarounds(self):
        candidates = []
        min_dd = float(self.parameters["min_drawdown_pct"])
        for sym in UNIVERSE:
            try:
                bars = self.get_historical_prices(sym, 120, "day")
                df = bars.df if bars is not None else None
                if df is None or len(df) < 25:
                    continue
                close = df["close"]
                last = float(close.iloc[-1])
                peak = float(close.max())
                sma20 = float(close.tail(20).mean())
                ret5 = (last / float(close.iloc[-6]) - 1.0) * 100.0
                ret20 = (last / float(close.iloc[-21]) - 1.0) * 100.0
                dd_pct = (1.0 - last / peak) * 100.0
                if dd_pct >= min_dd and (last >= sma20 or ret5 > 1.5):
                    candidates.append({
                        "symbol": sym,
                        "price": round(last, 2),
                        "drawdown_from_high_pct": round(dd_pct, 1),
                        "above_sma20": last >= sma20,
                        "ret_5d_pct": round(ret5, 1),
                        "ret_20d_pct": round(ret20, 1),
                    })
            except Exception:
                continue
        candidates.sort(key=lambda x: (x["above_sma20"], x["ret_20d_pct"]), reverse=True)
        return candidates[:6]

    def on_trading_iteration(self):
        shortlist = self._screen_turnarounds()
        if not shortlist and not self.get_positions():
            return
        research = self.agents["researcher"].run(
            task_prompt="Evaluate these turnaround candidates and current holdings.",
            context={
                "shortlist": shortlist,
                "previous_notes": self.vars.get("last_notes", "none yet"),
            },
        )
        self.vars.set("last_notes", research.summary)
        self.agents["trader"].run(
            task_prompt="Execute buys, holds, or exits based on the research.",
            context={
                "research": research.summary,
                "max_positions": self.parameters["max_positions"],
            },
        )


if __name__ == "__main__":
    from lumibot.credentials import IS_BACKTESTING

    if IS_BACKTESTING:
        from lumibot.backtesting import YahooDataBacktesting

        DiamondsInTheRoughStrategy.backtest(YahooDataBacktesting)
    else:
        DiamondsInTheRoughStrategy().run_live()
