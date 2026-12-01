# Method

I average institution ratios equally so each provider has one voice in the comparison. The pooled staff ratio is total EFTSL divided by total academic FTE, which weights larger providers more heavily. For the generated 2025 figures, the simple group average is 22.52 students per academic FTE and the pooled value is 21.95. Both use the ten providers with staff data; the pooled calculation divides summed EFTSL by summed academic FTE. The overview exposes the simple value, and a tooltip can show the pooled value.

When an institution has no academic staff figure, its staff ratio is blank. If a report converts that blank to zero, the flawed result treats missing data as a perfect ratio and shifts the mean. In this sample, the correct average is 22.52. Treating the missing provider as zero would incorrectly lower it to 20.47. The loader keeps the metric null and both average and rank functions exclude it. League score is the mean of available ranks for league metrics. Higher or lower is better according to each metric's direction. Ties share rank.

The minimum data rule is a minimum of eight valid institutions for a published group comparison. Below that threshold, group averages and league ranks should be hidden. The sample report has ten usable institutions for staff ratios.

Institution codes are used in analysis. The separate mapping file is private and should not be included in a published report. Grade shares must total 100 within 0.5 percentage points. Percentages outside 0 to 100 are rejected. Missing values remain blank, never zero.
