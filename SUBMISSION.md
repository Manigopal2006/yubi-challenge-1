# Problem 1 – High-Precision Bond Pricing Engine

Candidate Name: Manigopal Kakkireni
Institution & Roll Identifier: VIT-AP | 23BCE7466
GitHub Repository Link: [yubi-challenge-1](https://github.com/Manigopal2006/yubi-challenge-1)
Target Commit Hash: [Fill in the exact submission commit SHA]

## 1. Problem Definition

Price fixed-rate bonds deterministically from contractual terms, settlement, day-count rules, business-day adjustments, and a market zero curve. Return cash flows and risk measures with enough traceability to review each discounted payment. Estimate a price-dependent demand response as a separate, explicitly parameterized model.

## 2. Solution Approach with use case

1. An evaluator submits a JSON request containing bond terms, settlement date, zero curve nodes, and demand parameters.
2. The CLI validates the request and constructs immutable domain objects.
3. The schedule and business-day rules generate payment dates; coupons and redemption are calculated from face, coupon, and frequency.
4. The engine interpolates zero rates by tenor, discounts cash flows, and reports accrued interest, clean/dirty prices, duration, convexity, and demand.

Using a transparent zero curve and explicit conventions prioritizes explainability and input flexibility. It does not bootstrap curves because that requires instrument and market quote conventions absent from the challenge brief. Standard-library only avoids dependency resolution and supply-chain variability.

## 3. User Interface Design

The user interface is a line-oriented JSON request/response CLI suitable for automated evaluation. Errors are emitted as a concise JSON object on stderr with a nonzero exit code. `data/sample_bonds.json` is the complete example request.

## 4. System Architecture & Technical Approach

The code is separated into typed models, date/schedule utilities, day-count calculation, pricing engine, and CLI. Coupon amount is `face * annual_coupon_rate / frequency`. Cash-flow PV is `amount * exp(-z(t)*t)` under continuously compounded zero rates; `z(t)` is piecewise-linear in tenor with flat end extrapolation. Clean price is dirty PV less accrued interest. Duration and convexity are PV-weighted first and second moments of payment time. Demand follows `Q=Q0*(P/P0)^(-epsilon)`.

Amounts/rates use Decimal; discount exponential and demand power use the Python standard math library, converted to Decimal. The pinned runtime makes a fixed deployment repeatable, but math library variation means this is not a cross-platform bitwise guarantee.

## 5. Invariants, Concurrency & Edge Conditions

Input rejects unsupported frequency/convention, invalid tenor, duplicate curve tenor, nonpositive face/reference price, negative coupon, out-of-life settlement, and malformed schedules. Each future payment is included once; redemption is added only to maturity; clean plus accrued equals dirty within arithmetic precision. No mutable global pricing state exists, so independent requests can be processed concurrently by separate workers. Tests target schedule stubs, leap dates, weekend adjustments, monotone discounting under positive flat rates, accrued-interest decomposition, and malformed input.

## 6. Empirical Benchmarks & Performance Metrics

The reproducible microbenchmark in `benchmarks/run_benchmark.py` warms the engine, times 5,000 repeated sample valuations, and writes p50/p95/p99-style latency summary and throughput to `benchmarks/results.json`. The result records interpreter, host platform, workload size, timing method, and timestamp. It measures one in-process, single-threaded five-year semiannual bond with four curve nodes; it is not a production capacity claim or a stress-scale benchmark. Run `make benchmark` to regenerate on the evaluation host.

## 7. Trade-Off Analysis & Scalability Limits

The implementation favors readable scalar pricing over vectorization and market-data services. Runtime is O(N+M log M) per bond for N cash flows and M curve nodes (curve sorting); memory is O(N). At 10x scale, repeated curve sorting and Python object overhead become bottlenecks. Normalize and sort immutable curves once, batch discount calculations, then shard independent bonds across worker processes while preserving request-level deterministic ordering. Holiday calendars and curve bootstrap are deliberate extensions requiring independently validated market definitions.

## 8. AI Assistance Audit Log

OpenAI Codex was used to draft and implement the project. Initial generated day-count and schedule code can encode subtle convention assumptions: in particular, ACT/ACT-ICMA needs coupon reference-period context, and a weekend-only calendar cannot model local holidays. The implementation documents these constraints; the test suite exercises supported behavior. Before any production use, convention formulas should be cross-checked against a named market standard and an independent reference implementation.
