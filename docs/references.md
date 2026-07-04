# References

Definitions and conventions used in `docs/methodology.md`.

- Markowitz, H. (1952). "Portfolio Selection." *Journal of Finance*, 7(1).
  (Mean-variance optimization, the efficient frontier.)
- Merton, R. C. (1972). "An Analytic Derivation of the Efficient Portfolio
  Frontier." *Journal of Financial and Quantitative Analysis*, 7(4).
  (Closed-form frontier / minimum-variance solutions.)
- Sharpe, W. F. (1964). "Capital Asset Prices." *Journal of Finance*, 19(3).
  (The tangency portfolio / capital market line.)
- Tobin, J. (1958). "Liquidity Preference as Behavior Towards Risk." *Review of
  Economic Studies*, 25(2). (Two-fund separation.)
- Best, M. J., & Grauer, R. R. (1991). "On the Sensitivity of Mean-Variance
  Efficient Portfolios to Changes in Asset Means." *Review of Financial
  Studies*, 4(2). (Estimation-error sensitivity of μ.)

## Tools & data

- Quadratic programming: `scipy.optimize.minimize` (SLSQP).
- Risk-free rate: FRED series **DGS3MO** — <https://fred.stlouisfed.org/series/DGS3MO>.
- Returns and metrics: **Project 2 (pae)** —
  <https://github.com/HoGSwain/portfolio-analytics-engine> — which sources data
  from **Project 1 (fmde)**.
