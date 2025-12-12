import unittest
from pricing_engine import calculate_quote_logic

class PricingLogicTestCase(unittest.TestCase):
    def test_small_case(self):
        # 5k units, 1 seat, 1 year
        tcv, breakdown = calculate_quote_logic(5000, 1, 1, 0)
        print(f"\nSmall Case TCV: {tcv}")
        self.assertAlmostEqual(tcv, 76264.0, places=2)
        
    def test_tiered_case(self):
        # 20k units, 10 seats, 1 year
        tcv, breakdown = calculate_quote_logic(20000, 10, 1, 0)
        print(f"\nTiered Case TCV: {tcv}")
        self.assertAlmostEqual(tcv, 210640.0, places=2)

if __name__ == '__main__':
    unittest.main()
