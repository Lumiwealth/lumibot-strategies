"""Diamonds in the Rough (AI Turnaround Strategy).

Hybrid Python + AI strategy: Python screens a sector-diversified 50-stock US
large-cap universe for stocks down sharply from their highs and ranks them by
early rebound momentum. A research agent checks SEC filings, fundamentals, news,
and insider/politician/13F signals for real catalysts, and a trading + risk
agent builds a diversified 5 to 10 stock turnaround portfolio and manages exits.

Follow live trades, performance, and one-click clone on BotSpot Marketplace:
https://botspot.trade/marketplace
"""

from lumibot.credentials import IS_BACKTESTING
from lumibot.entities import Asset, TradingFee
from lumibot.strategies import Strategy
from lumibot.traders import Trader

UNIVERSE = [
    # Tech & Software
    "NVDA", "AMD", "INTC", "ADBE", "CRM", "NOW", "PANW", "CRWD", "ZS", "SNOW",
    # Consumer & Retail
    "AMZN", "NKE", "SBUX", "LULU", "TGT", "DIS", "EL", "ABNB", "DASH", "UBER",
    # Healthcare & Biotech
    "UNH", "PFE", "MRNA", "CVS", "HUM", "BMY", "GILD", "DXCM", "ISRG", "ZTS",
    # Financials & Fintech
    "PYPL", "SQ", "COIN", "SOFI", "SCHW", "BAC", "C", "AIG",
    # Industrials, Energy & Communications
    "BA", "UPS", "FDX", "CAT", "DE", "FSLR", "ENPH", "SLB", "HAL", "CMCSA", "NFLX", "META",
]


class DiamondsInTheRoughStrategy(Strategy):
    parameters = {
        "model": "openai/gpt-6-luna",
        "min_drawdown_pct": 10.0,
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
                "You investigate beaten-down US stocks showing stabilization or early rebound momentum. "
                "For the shortlisted candidates (and any currently held stocks), check recent SEC filings, "
                "income statements, balance sheets, news, and any insider/politician/13F signals. Separate "
                "genuine comeback candidates (intact business, stabilizing or improving revenue/margins, "
                "manageable debt) from structurally distressed falling knives. Always rank the entire "
                "shortlist across sectors and recommend a DIVERSIFIED basket of 5 to 10 turnaround buys "
                "with target weights capped at max_weight_pct per stock and exit triggers. Use only "
                "information available by today. Do not trade."
            ),
        )
        self.agents.create(
            name="trader",
            model=model,
            allow_trading=True,
            system_prompt=(
                "Act as portfolio trader and risk manager for a DIVERSIFIED basket of turnaround stocks. "
                "Target 5 to 10 distinct holdings across sectors whenever viable candidates exist (NEVER "
                "concentrate 100% into 1 or 2 stocks). Cap EVERY single stock at max_weight_pct of equity "
                "(default 20% max per ticker) and avoid putting more than 40% in one sector. If fewer "
                "than 5 stocks pass research on a given day, still buy the approved picks up to "
                "max_weight_pct each and keep the rest in cash rather than refusing all trades. Size "
                "orders using market_last_prices (or market_quotes when available), deploy up to ~95% of "
                "equity across approved picks, use batch orders where helpful, hold winners while the "
                "rebound thesis holds, trim/exit broken theses, never short, and never exceed cash."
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
                if dd_pct >= min_dd:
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
        candidates.sort(key=lambda x: (x["above_sma20"], x["ret_5d_pct"] > 0, x["ret_20d_pct"]), reverse=True)
        return candidates[:12]

    def on_trading_iteration(self):
        shortlist = self._screen_turnarounds()
        if not shortlist and not self.get_positions():
            return
        research = self.agents["researcher"].run(
            task_prompt="Evaluate these turnaround candidates across sectors and recommend a diversified 5 to 10 stock basket.",
            context={
                "shortlist": shortlist,
                "target_min_positions": self.parameters["target_min_positions"],
                "max_positions": self.parameters["max_positions"],
                "max_weight_pct": self.parameters["max_weight_pct"],
                "previous_notes": self.vars.get("last_notes", "none yet"),
            },
        )
        self.vars.set("last_notes", research.summary)
        self.agents["trader"].run(
            task_prompt="Build and maintain a diversified turnaround portfolio respecting per-stock and sector caps.",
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
