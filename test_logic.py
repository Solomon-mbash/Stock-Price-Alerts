import unittest
from unittest.mock import patch, MagicMock
import os
import main

class TestStockWatcher(unittest.TestCase):
    @patch('requests.get')
    def test_stock_data_parsing(self, mock_get):
        # Mock Alpha Vantage response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "Time Series (Daily)": {
                "2024-12-11": {"4. close": "160.00"},
                "2024-12-10": {"4. close": "150.00"}
            }
        }
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        with patch.dict(os.environ, {"STOCK_API_KEY": "test"}):
            percentage_change = main.get_stock_data()
            self.assertAlmostEqual(percentage_change, 6.666666666666667)

    def test_percentage_change_formula(self):
        yesterday_closing_price = 160.0
        day_before_yesterday_closing_price = 150.0
        difference = yesterday_closing_price - day_before_yesterday_closing_price
        percentage_change = (difference / day_before_yesterday_closing_price) * 100
        self.assertAlmostEqual(percentage_change, 6.666666666666667)

if __name__ == '__main__':
    unittest.main()
