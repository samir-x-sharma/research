library(data.table)
library(TTR)

compute_curve_signals_r <- function(dt, leg_front = "ZF", leg_back = "ZN", lookback = 60, z_entry = 1.75) {
  res <- copy(dt)
  mf <- ifelse(leg_front == "ZT", 2000, 1000)
  mb <- 1000
  res[, dv01_front := (px_front * cf_front * dur_front * mf) / 10000]
  res[, dv01_back  := (px_back  * cf_back  * dur_back  * mb) / 10000]
  base_back <- ifelse(leg_front == "ZF" & leg_back == "ZN", 2L, 1L)
  res[, qty_back  := base_back]
  res[, qty_front := as.integer(round((dv01_back / dv01_front) * base_back))]
  res[, spread_usd := (qty_front * px_front * mf) - (qty_back * px_back * mb)]
  res[, z_score    := (spread_usd - runMean(spread_usd, n = lookback)) / runSD(spread_usd, n = lookback)]
  res[, is_friday     := data.table::wday(date) == 6]
  res[, weekly_signal := fifelse(is_friday & !is.na(z_score) & z_score <= -z_entry,  1L,
                         fifelse(is_friday & !is.na(z_score) & z_score >=  z_entry, -1L, 0L))]
  return(res)
}
