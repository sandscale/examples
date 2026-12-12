package shop

// Total sums the prices and takes a percentage discount off.
func Total(prices []int, discountPct int) int {
	sum := 0
	for _, p := range prices {
		sum += p
	}
	return sum - sum*discountPct/100
}
