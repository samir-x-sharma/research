source("r/curve_signals.R")

backtest_weekly_r <- function(dt, leg_front = "ZF", leg_back = "ZN", stop_usd = 1250, max_hold = 15) {
  mf <- ifelse(leg_front == "ZT", 2000, 1000); mb <- 1000
  trades <- list(); pos <- 0L; pending <- 0L; entry_d <- as.Date(NA); entry_s <- 0; qf <- 0L; qb <- 0L; hold <- 0L
  for (i in seq_len(nrow(dt))) {
    if (pos == 0L && pending != 0L) {
      pos <- pending; pending <- 0L; entry_d <- dt$date[i]; qf <- dt$qty_front[i]; qb <- dt$qty_back[i]
      entry_s <- (qf * dt$px_front[i] * mf) - (qb * dt$px_back[i] * mb); hold <- 0L; next
    }
    if (pos != 0L) {
      hold <- hold + 1L
      curr_s <- (qf * dt$px_front[i] * mf) - (qb * dt$px_back[i] * mb)
      net <- pos * (curr_s - entry_s) - 2 * (qf * 0.85 + qb * 0.85)
      if ((pos == 1L && dt$z_score[i] >= 0) || (pos == -1L && dt$z_score[i] <= 0) || net <= -stop_usd || hold >= max_hold) {
        trades[[length(trades) + 1L]] <- data.table(entry = entry_d, exit = dt$date[i], days = hold, net_pnl = round(net, 2))
        pos <- 0L
      }
    }
    if (pos == 0L && dt$weekly_signal[i] != 0L) pending <- dt$weekly_signal[i]
  }
  rbindlist(trades)
}
