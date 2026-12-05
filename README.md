# Yubi Bond Pricing Engine

Project 1: a deterministic, dependency-free fixed income pricing service. It reads one JSON pricing request on stdin and writes clean/dirty price, accrued interest, cash-flow present values, duration, convexity, and an illustrative constant-elasticity demand estimate as JSON.

## Run

From the repository root, run the complete sample end to end with one command:

```sh
make run
```

Or run the pinned container image:

```sh
docker build -t yubi-bond-engine .
docker run --rm yubi-bond-engine < sample.json
```

Python 3.11+ is required locally; runtime uses only the standard library. Docker pins Python 3.12.8 and Debian Bookworm. Input schema and assumptions are demonstrated in `sample.json`.

## Architecture and flow

`src/bond_engine/cli.py` validates JSON and builds immutable typed request objects. `schedule.py` generates coupon schedules and applies weekend business-day adjustments; `day_count.py` handles accrual conventions; `pricer.py` discounts cash flows on the zero curve; `elasticity.py` estimates price-sensitive demand.

## Benchmark

Run `make benchmark` to warm up and time 5,000 repeated valuations of the sample bond. The script writes raw summary metrics and host details to `benchmarks/results.json`; override the workload with `python3 benchmarks/run_benchmark.py --iterations 20000`. These are single-process microbenchmark results for this machine, not production capacity guarantees.

The engine uses `Decimal` for rates, amounts, and reported arithmetic. Exponential discount factors and the demand power use Python's standard-library `math` functions, converted to Decimal at the boundary; this makes the current implementation portable and deterministic within a fixed Python/libm environment, but not bit-identical across all platforms. For cross-platform bitwise parity, replace those two operations with a specified decimal transcendental implementation or precomputed fixed-point approximation and pin the runtime image.

## Supported conventions and limitations

Day counts: `ACT/360`, `ACT/365F`, `ACT/ACT`, `ACT/ACT-ICMA`, `30E/360`, and `30/360-US`. Coupon frequencies: annual, semiannual, quarterly, monthly. Stub labels: `SHORT_FRONT`, `LONG_FRONT`, `SHORT_BACK`, `LONG_BACK`. Business-day rules: `NONE`, `FOLLOWING`, `MODIFIED_FOLLOWING`, `PRECEDING` on a weekend-only calendar. Curve node zero rates are continuously compounded; interpolation is linear in zero rate, with flat extrapolation at either end. Bond price is per the supplied face amount. Demand uses `Q=Q0*(P/P0)^(-epsilon)` and is an illustrative market response model, not an executable demand forecast.

No holiday calendars, ex-coupon rules, amortization, floating coupons, inflation indexation, credit spreads, or market quote bootstrapping are included. These need explicit product/market conventions and validated source data before deployment. Production use should also add currency rounding and audit-grade market-data provenance.

## Project layout

```text
src/bond_engine/ pricing modules and JSON CLI
tests/          unit, edge, invariant tests
data/           runnable evaluation request
benchmarks/     benchmark script and recorded results
SUBMISSION.md  technical defense write-up
Dockerfile     pinned runtime image
Makefile       one-command sample execution
```
