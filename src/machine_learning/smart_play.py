"""
Playing smarter without predicting: what the mathematics of the game does allow.

No method predicts the numbers better than chance (see ``docs/ML_RESEARCH.md`` §5–5h), so the winning
odds of a ticket are fixed. What a player still controls:

* **which game** - Mega 6/45 pays something to 1 ticket in 42, Power 6/55 to 1 in 75;
* **when to play** - the expected return of a ticket grows with the jackpot; it is computed here after
  the 10% personal income tax on the part of a prize above 10 million VND and after sharing a jackpot with
  other winners (their number is Poisson with mean ``tickets sold × P(jackpot)``);
* **how tickets are spread** - for the same money the expected number of prizes is the same, but tickets
  that share few numbers win *something* in more draws, while tickets built from a few numbers win
  together or not at all;
* **which combinations** - every combination is equally likely, but popular ones (birthdays, sequences,
  multiples, the last result) share a jackpot with more people. Avoiding them changes the payout, not
  the odds.

Writes nothing; ``smart_payload`` feeds the dashboard and ``main`` prints the summary::

    uv run --extra ml python src/machine_learning/smart_play.py
"""

import math
from itertools import combinations
from typing import Dict, List, Optional, Sequence

import click
import numpy as np
import pandas as pd

from machine_learning.games import GAMES, GameSpec

TAX_RATE = 0.10
TAX_FREE = 10_000_000
SHARED_TIERS = ("jackpot1", "jackpot2")
SPREAD_MAX = 30
SIMULATIONS = 40_000
CLUSTER_NUMBERS = 8


def after_tax(prize: float, tax: bool = True) -> float:
    """Prize kept after the 10% personal income tax on the part above 10 million VND."""
    return prize - TAX_RATE * max(0.0, prize - TAX_FREE) if tax else prize


def share_factor(other_winners: float) -> float:
    """Expected share of a jackpot when the other winners are Poisson with mean ``other_winners``."""
    lam = max(0.0, other_winners)
    return 1.0 if lam < 1e-12 else (1 - math.exp(-lam)) / lam


def ticket_ev(
    game: GameSpec,
    jackpot1: Optional[float] = None,
    jackpot2: Optional[float] = None,
    tickets_sold: float = 0.0,
    tax: bool = True,
) -> dict:
    """Expected prize of one ticket; jackpots default to the game's minimum values."""
    probs = game.tier_probabilities()
    values = {t.key: t.value for t in game.tiers}
    if jackpot1 is not None:
        values["jackpot1"] = jackpot1
    if jackpot2 is not None and "jackpot2" in values:
        values["jackpot2"] = jackpot2
    tiers = []
    for t in game.tiers:
        share = share_factor(tickets_sold * probs[t.key]) if t.key in SHARED_TIERS else 1.0
        ev = probs[t.key] * after_tax(values[t.key] * share, tax)
        tiers.append({"key": t.key, "label": t.label, "value": values[t.key], "share": share, "ev": ev})
    ev = sum(t["ev"] for t in tiers)
    return {"ev": ev, "return": ev / game.ticket_price, "tiers": tiers}


def break_even_jackpot(
    game: GameSpec, jackpot2: Optional[float] = None, tickets_sold: float = 0.0, tax: bool = True
) -> float:
    """Jackpot 1 at which a ticket's expected prize equals its price.

    Above 10 million VND the after-tax prize is linear in the jackpot, so the answer is exact.
    """
    p1 = game.tier_probabilities()["jackpot1"]
    share = share_factor(tickets_sold * p1)
    others = ticket_ev(game, 0.0, jackpot2, tickets_sold, tax)["ev"]  # jackpot 1 worth 0 here
    rate, offset = (1 - TAX_RATE, TAX_RATE * TAX_FREE) if tax else (1.0, 0.0)
    return (game.ticket_price - others - p1 * offset) / (p1 * share * rate)


def odds_table(game: GameSpec) -> dict:
    """Probability, 1-in-N odds and expected value of every prize tier at the minimum jackpots."""
    probs = game.tier_probabilities()
    any_prize = sum(probs.values())
    return {
        "tiers": [
            {"key": t.key, "label": t.label, "value": t.value, "p": probs[t.key], "one_in": 1 / probs[t.key]}
            for t in game.tiers
        ],
        "any_prize": any_prize,
        "combinations": math.comb(game.pool, game.pick),
        "ev_min": ticket_ev(game, tax=False)["ev"],
        "ev_min_tax": ticket_ev(game)["ev"],
        "break_even": break_even_jackpot(game, tax=False),
        "break_even_tax": break_even_jackpot(game),
    }


# ---------------------------------------------------------------------------- how tickets are spread


def random_tickets(game: GameSpec, n: int, rng: np.random.Generator) -> List[List[int]]:
    """``n`` independent random tickets (they may share numbers)."""
    return [sorted(int(x) for x in rng.choice(game.pool, game.pick, replace=False) + game.min_val) for _ in range(n)]


def spread_tickets(game: GameSpec, n: int, rng: np.random.Generator) -> List[List[int]]:
    """``n`` tickets sharing as few numbers as possible: disjoint blocks of a shuffled pool, reshuffled
    once every number has been used."""
    out: List[List[int]] = []
    while len(out) < n:
        order = rng.permutation(game.pool) + game.min_val
        for start in range(0, game.pool - game.pick + 1, game.pick):
            if len(out) == n:
                break
            out.append(sorted(int(x) for x in order[start : start + game.pick]))
    return out


def cluster_tickets(game: GameSpec, n: int, rng: np.random.Generator) -> List[List[int]]:
    """``n`` tickets built from only ``CLUSTER_NUMBERS`` numbers (like a "bao 8" or the voting tickets)."""
    numbers = sorted(int(x) for x in rng.choice(game.pool, CLUSTER_NUMBERS, replace=False) + game.min_val)
    combos = list(combinations(numbers, game.pick))
    pick = rng.choice(len(combos), min(n, len(combos)), replace=False)
    return [list(combos[i]) for i in pick]


LAYOUTS = {
    "spread": ("Phủ đều (ít trùng số)", spread_tickets),
    "random": ("Ngẫu nhiên độc lập", random_tickets),
    "cluster": (f"Dồn quanh {CLUSTER_NUMBERS} số", cluster_tickets),
}


def _matches(tickets: np.ndarray, draws: np.ndarray, pool: int) -> np.ndarray:
    """Main matches of every ticket in every draw: ``(n_draws, n_tickets)``."""
    t_hot = np.zeros((tickets.shape[0], pool + 1), dtype=np.int8)
    np.put_along_axis(t_hot, tickets, 1, axis=1)
    d_hot = np.zeros((draws.shape[0], pool + 1), dtype=np.int8)
    np.put_along_axis(d_hot, draws, 1, axis=1)
    return d_hot.astype(np.int16) @ t_hot.T.astype(np.int16)


def layout_stats(
    game: GameSpec, layout: str, n: int, draws: np.ndarray, rng: np.random.Generator, redraw_every: int = 1
) -> dict:
    """Share of draws with at least one prize (3+ matches) and with a 4+ match, and prizes per draw.

    A new set of tickets is made for every ``redraw_every`` draws, so the result does not hang on one set.
    """
    make = LAYOUTS[layout][1]
    any_hit = four = prizes = 0
    for start in range(0, len(draws), redraw_every):
        block = draws[start : start + redraw_every]
        tickets = np.asarray(make(game, n, rng))
        m = _matches(tickets, block, game.max_val)
        any_hit += int((m >= 3).any(axis=1).sum())
        four += int((m >= 4).any(axis=1).sum())
        prizes += int((m >= 3).sum())
    total = len(draws)
    return {"any": any_hit / total, "four": four / total, "prizes": prizes / total, "draws": total}


def layout_curves(game: GameSpec, sizes: Sequence[int], sims: int = SIMULATIONS, seed: int = 1) -> dict:
    """``P(at least one prize in a draw)`` against the number of tickets for every layout.

    Independent random tickets have the exact answer ``1 - (1 - p)^n``; the other layouts are simulated
    on ``sims`` random draws with a new set of tickets every 20 draws.
    """
    rng = np.random.default_rng(seed)
    draws = np.argsort(rng.random((sims, game.pool)), axis=1)[:, : game.pick] + game.min_val
    probs = game.tier_probabilities()
    p_any = sum(probs.values())
    p_four = sum(v for k, v in probs.items() if k != "third")
    out: Dict[str, List[dict]] = {}
    for layout in LAYOUTS:
        rows = []
        for n in sizes:
            if layout == "random":
                exact = {"any": 1 - (1 - p_any) ** n, "four": 1 - (1 - p_four) ** n, "prizes": n * p_any}
                rows.append({"n": n, **exact, "draws": 0})
                continue
            if layout == "cluster" and n > math.comb(CLUSTER_NUMBERS, game.pick):
                continue
            rows.append({"n": n, **layout_stats(game, layout, n, draws, rng, redraw_every=20)})
        out[layout] = rows
    return out


def backtest_layouts(game: GameSpec, results: Sequence[Sequence[int]], n: int = 10, seed: int = 2) -> dict:
    """The same comparison on real results (new random tickets every draw, 200 repetitions)."""
    rng = np.random.default_rng(seed)
    draws = np.asarray([sorted(r) for r in results])
    out = {}
    for layout in LAYOUTS:
        reps = [layout_stats(game, layout, n, draws, rng) for _ in range(200)]
        out[layout] = {k: float(np.mean([r[k] for r in reps])) for k in ("any", "four", "prizes")}
    return {"n": n, "draws": len(draws), "layouts": out}


# ---------------------------------------------------------------------------- popular combinations


def popular_flags(ticket: Sequence[int], game: GameSpec, last: Sequence[int] = ()) -> List[str]:
    """Patterns many players pick (so a jackpot on them is shared by more people)."""
    t = sorted(ticket)
    flags = []
    if all(x <= 31 for x in t):
        flags.append("Toàn số ≤ 31 (ngày sinh)")
    longest = 2
    s = set(t)
    for a, b in combinations(t, 2):
        step, length, x = b - a, 2, b
        while x + step in s:
            x += step
            length += 1
        longest = max(longest, length)
    if longest >= 4:
        flags.append("Có cấp số cộng 4+ số (5-10-15-20…)")
    run = best = 1
    for a, b in zip(t, t[1:]):
        run = run + 1 if b == a + 1 else 1
        best = max(best, run)
    if best >= 3:
        flags.append("Có 3+ số liên tiếp")
    tails: Dict[int, int] = {}
    for x in t:
        tails[x % 10] = tails.get(x % 10, 0) + 1
    if max(tails.values()) >= 4:
        flags.append("4+ số cùng đuôi")
    if t[-1] - t[0] <= 2 * game.pick:
        flags.append("Dồn trong một khoảng hẹp")
    if len(set(t) & set(last)) >= 3:
        flags.append("Lặp 3+ số kỳ trước")
    if all(x % 2 == t[0] % 2 for x in t):
        flags.append("Toàn chẵn hoặc toàn lẻ")
    return flags


def unpopular_ticket(game: GameSpec, rng: np.random.Generator, last: Sequence[int] = ()) -> List[int]:
    """A random ticket that avoids every popular pattern (same odds, fewer people to share with)."""
    while True:
        ticket = random_tickets(game, 1, rng)[0]
        if not popular_flags(ticket, game, last):
            return ticket


def flagged_share(game: GameSpec, samples: int = 20_000, seed: int = 3) -> Dict[str, float]:
    """Share of random tickets showing each pattern (how much the filter removes)."""
    rng = np.random.default_rng(seed)
    last = random_tickets(game, 1, rng)[0]
    counts: Dict[str, int] = {}
    flagged = 0
    for ticket in random_tickets(game, samples, rng):
        flags = popular_flags(ticket, game, last)
        flagged += bool(flags)
        for f in flags:
            counts[f] = counts.get(f, 0) + 1
    return {"any": flagged / samples, **{k: v / samples for k, v in sorted(counts.items(), key=lambda x: -x[1])}}


# ---------------------------------------------------------------------------- dashboard


def smart_payload(game: GameSpec, df: Optional[pd.DataFrame] = None, since: str = "2026-01-01") -> dict:
    """Odds, expected value, break-even jackpots, layout curves and the popular-pattern filter."""
    sizes = [1, 2, 3, 5, 10, 15, 20, 25, SPREAD_MAX]
    payload = {
        "ticket_price": game.ticket_price,
        "pick": game.pick,
        "pool": game.pool,
        "min_val": game.min_val,
        "tax": {"rate": TAX_RATE, "free": TAX_FREE},
        "odds": odds_table(game),
        "shared_tiers": list(SHARED_TIERS),
        "break_even_by_sales": [
            {"tickets_sold": n, "jackpot": break_even_jackpot(game, tickets_sold=n)}
            for n in (0, 1_000_000, 3_000_000, 5_000_000, 10_000_000)
        ],
        "layouts": {k: v[0] for k, v in LAYOUTS.items()},
        "curves": layout_curves(game, sizes),
        "flags": flagged_share(game),
        "cluster_numbers": CLUSTER_NUMBERS,
    }
    if df is not None:
        shown = df[[str(d) >= since for d in df["date"]]]
        if len(shown):
            payload["backtest"] = {"since": since, **backtest_layouts(game, list(shown["result"]))}
    return payload


@click.command()
def main() -> None:
    """Print odds, break-even jackpots and the ticket-layout comparison."""
    from machine_learning.analysis import load_draws

    for game in GAMES.values():
        p = smart_payload(game, load_draws(game))
        o = p["odds"]
        click.echo(f"\n== {game.title}: any prize 1 in {1 / o['any_prize']:.1f}")
        click.echo(f"  EV at minimum jackpots: {o['ev_min']:.0f} VND ({o['ev_min_tax']:.0f} after tax)")
        click.echo(
            f"  break-even jackpot: {o['break_even'] / 1e9:.1f} bn, after tax {o['break_even_tax'] / 1e9:.1f} bn"
        )
        for row in p["break_even_by_sales"]:
            click.echo(f"    with {row['tickets_sold']:>10,} tickets sold: {row['jackpot'] / 1e9:8.1f} bn")
        for layout, rows in p["curves"].items():
            r10 = next(r for r in rows if r["n"] == 10)
            click.echo(f"  10 tickets {layout:<8} P(any prize) {r10['any']:.3f}  prizes/draw {r10['prizes']:.3f}")
        bt = p.get("backtest")
        if bt:
            click.echo(f"  2026 real draws ({bt['draws']}):")
            for layout, r in bt["layouts"].items():
                click.echo(f"    {layout:<8} any {r['any']:.3f} 4+ {r['four']:.4f} prizes/draw {r['prizes']:.3f}")
        click.echo(f"  random tickets with a popular pattern: {p['flags']['any']:.1%}")


if __name__ == "__main__":
    main()
