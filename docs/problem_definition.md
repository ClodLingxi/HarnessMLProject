# Problem Definition

Forecast next-day 15-minute real-time prices for the Mengxi node and convert
those forecasts into a constrained storage dispatch submission.

The official daily decision metric is:

`Profit = sum_{t=0}^{95} P_t * E_t`

The final score is the average daily Profit over test days. The 15-minute
resolution defines only the 96 rows per day and the 8-consecutive-row operation
length; Profit must not be multiplied by a 0.25 hour factor.

Dispatch constraints:

- `E_t` must be one of `-1000`, `0`, or `1000`.
- A day may contain no operation.
- If a day operates, it must contain one complete charge block and one complete
  discharge block.
- Each block is exactly 8 consecutive points.
- The discharge block must occur after the charge block on the same day.
