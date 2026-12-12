package shop

import "testing"

func TestTotal(t *testing.T) {
	cases := []struct {
		name     string
		prices   []int
		discount int
		want     int
	}{
		{"empty", nil, 0, 0},
		{"no discount", []int{100, 250}, 0, 350},
		{"ten percent", []int{100, 250}, 10, 315},
		{"rounds up", []int{199}, 15, 169},
		{"never negative", []int{50}, 150, 0},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			if got := Total(c.prices, c.discount); got != c.want {
				t.Errorf("Total(%v, %d) = %d, want %d", c.prices, c.discount, got, c.want)
			}
		})
	}
}
