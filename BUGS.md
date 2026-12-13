
# Bug Fix Report

| # | Ticket | Side (client / server / contract) | Cause in the code | Fix | Test that proves it |
|---|---|---|---|---|---|
| 1 | Peak hour calculation | server | Used `hour > PEAK_FROM` | Changed to `hour >= PEAK_FROM` | test_six_pm_is_peak_hour |
| 2 | Closing time validation | server | Rejected bookings ending exactly at 22:00 | Changed `>=` to `>` | test_nine_pm_one_hour_is_valid |
| 3 | GST rounding | server | Used integer truncation | Implemented half-up rounding | test_gst_rounds_half_up |
| 4 | India timezone date | client | Used UTC date from `toISOString()` | Used Asia/Kolkata timezone | todayISO uses India timezone |
| 5 | Quote URL parameter | contract | Sent `start` instead of `start_hour` | Corrected query parameter | buildQuoteUrl uses start_hour |
| 6 | Quote total display | client | Read `total_amount` instead of `total` | Corrected response property | quoteSummary displays the correct total |
