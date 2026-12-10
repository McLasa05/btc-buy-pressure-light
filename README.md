# BTC Buy Pressure Light

A GenLayer Intelligent Contract that works as a traffic light for Bitcoin buying pressure.

Every time someone calls `update()`, GenLayer validators read the last **closed** hourly BTC/USDT candle from Binance's public market data, compute which share of the volume was aggressive buying (taker buy volume), agree on that number through consensus, and store a color:

| Buy percentage | Color | Meaning |
| --- | --- | --- |
| `>= green_level` | green | Strong buying pressure |
| `<= red_level` | red | Strong selling pressure |
| in between | amber | Balanced market |

The owner sets both levels at deploy time and can change them later.

## Why it is useful

It is a small on-chain **oracle**: other contracts or dApps can read a market signal (buy vs. sell pressure) without trusting a single server. It is meant as an alert, not as trading advice.

## How it works

1. `update()` runs a **non-deterministic block** (`fetch_percentage`) that calls `gl.nondet.web.get()` on Binance's public endpoint.
2. It uses `candles[0]`, the last **closed** hour. Closed-candle data no longer changes, so every validator computes the same percentage and `gl.eq_principle.strict_eq()` reaches consensus. Using the current open hour (`candles[1]`) would give each validator a different value.
3. After consensus, normal deterministic code stores the percentage and picks the color.
4. If the data source is unreachable, the transaction fails and the last stored color is kept.

## Methods

| Method | Type | Description |
| --- | --- | --- |
| `__init__(green_level, red_level)` | constructor | Sets the levels (0-100). `red_level` must be lower than `green_level` |
| `set_levels(green_level, red_level)` | write, owner only | Changes the levels |
| `update()` | write | Fetches the last closed hour and recomputes percentage and color |
| `get_status()` | view | Returns color, buy percentage and levels |

## Try it in GenLayer Studio

1. Open [GenLayer Studio](https://studio.genlayer.com) and create a new contract with `btc_buy_pressure_light.py`.
2. Deploy with `green_level = 55` and `red_level = 45`.
3. Call `get_status()`: `Color: no data | Buy: 0% | ...`
4. Send `update()` and wait until it is FINALIZED.
5. Call `get_status()` again.

Example result from a test run:

```
Color: amber | Buy: 51% | Green from 55% | Red up to 45%
```

![Deployed contract and update() finalized in GenLayer Studio](studio-result.png)

## Data source

Binance public market data: `https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1h&limit=2`
Index 5 of a candle is total volume; index 9 is taker buy volume.

## Possible improvements

- Support other pairs (ETH, SOL) as a parameter.
- Keep a short history of the last colors.
- Combine volume pressure with price levels.

## Author

McLasa, built while learning GenLayer Intelligent Contracts.

## License

MIT
