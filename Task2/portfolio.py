#!/usr/bin/env python3
"""Investment portfolio tracking utility."""

import csv
import os
from datetime import datetime
from typing import Dict, List, Optional

CSV_FILE = "constituents.csv"
SUMMARY_FILE = "portfolio_summary.csv"


def load_stock_data(filepath: str) -> Dict[str, dict]:
    """Load stock data from CSV into a dictionary keyed by symbol."""
    stocks = {}
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                symbol = row.get('Symbol', '').strip()
                if symbol:
                    stocks[symbol] = {
                        'Security': row.get('Security', ''),
                        'GICS Sector': row.get('GICS Sector', ''),
                        'GICS Sub-Industry': row.get('GICS Sub-Industry', ''),
                        'Headquarters Location': row.get('Headquarters Location', ''),
                        'CIK': row.get('CIK', ''),
                        'Founded': row.get('Founded', '')
                    }
    except FileNotFoundError:
        print(f"Warning: Stock data file '{filepath}' not found.")
    return stocks


def get_stock_info(symbol: str, stock_data: Dict[str, dict]) -> Optional[dict]:
    """Get stock information by symbol."""
    symbol = symbol.upper().strip()
    if symbol in stock_data:
        return {'symbol': symbol, **stock_data[symbol]}
    return None


class Portfolio:
    """Portfolio tracker for stock holdings."""

    def __init__(self, stock_data: Dict[str, dict]):
        self.holdings: Dict[str, dict] = {}
        self.stock_data = stock_data

    def add_position(self, symbol: str, buy_price: float, quantity: float) -> bool:
        """Add or update a stock position."""
        symbol = symbol.upper().strip()
        if symbol not in self.stock_data:
            print(f"Warning: Symbol '{symbol}' not found in stock database.")
            return False

        if symbol in self.holdings:
            # Update existing position
            old_cost = self.holdings[symbol]['buy_price']
            old_qty = self.holdings[symbol]['quantity']
            total_cost = (old_cost * old_qty) + (buy_price * quantity)
            total_qty = old_qty + quantity
            self.holdings[symbol]['buy_price'] = total_cost / total_qty
            self.holdings[symbol]['quantity'] = total_qty
        else:
            self.holdings[symbol] = {
                'buy_price': buy_price,
                'quantity': quantity
            }
        return True

    def set_current_price(self, symbol: str, current_price: float) -> bool:
        """Set the current market price for a symbol."""
        symbol = symbol.upper().strip()
        if symbol in self.holdings:
            self.holdings[symbol]['current_price'] = current_price
            return True
        return False

    def calculate_position_details(self, symbol: str, current_price: float) -> dict:
        """Calculate gain/loss for a position."""
        if symbol not in self.holdings:
            return {}

        pos = self.holdings[symbol]
        buy_price = pos['buy_price']
        quantity = pos['quantity']

        invested = buy_price * quantity
        current_value = current_price * quantity
        gain_loss = current_value - invested
        pct_gain_loss = (gain_loss / invested * 100) if invested > 0 else 0

        return {
            'symbol': symbol,
            'buy_price': buy_price,
            'current_price': current_price,
            'quantity': quantity,
            'invested': invested,
            'current_value': current_value,
            'gain_loss': gain_loss,
            'pct_gain_loss': pct_gain_loss
        }

    def calculate_total_performance(self) -> dict:
        """Calculate overall portfolio performance."""
        if not self.holdings:
            return {'total_invested': 0, 'total_value': 0, 'total_gain_loss': 0,
                    'pct_gain_loss': 0, 'positions': []}

        positions = []
        total_invested = 0
        total_value = 0

        for symbol, pos in self.holdings.items():
            current_price = pos.get('current_price', pos['buy_price'])
            details = self.calculate_position_details(symbol, current_price)
            positions.append(details)
            total_invested += details['invested']
            total_value += details['current_value']

        total_gain_loss = total_value - total_invested
        pct_gain_loss = (total_gain_loss / total_invested * 100) if total_invested > 0 else 0

        return {
            'total_invested': total_invested,
            'total_value': total_value,
            'total_gain_loss': total_gain_loss,
            'pct_gain_loss': pct_gain_loss,
            'positions': positions
        }

    def clear_prices(self):
        """Clear all current prices."""
        for pos in self.holdings.values():
            if 'current_price' in pos:
                del pos['current_price']


def write_summary_csv(filepath: str, portfolio: Portfolio, timestamp: str) -> bool:
    """Write portfolio summary to CSV file."""
    performance = portfolio.calculate_total_performance()

    fieldnames = ['symbol', 'security', 'sector', 'buy_price', 'current_price',
                  'quantity', 'invested', 'current_value', 'gain_loss', 'pct_gain_loss']

    try:
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for pos in performance['positions']:
                symbol = pos['symbol']
                stock_info = portfolio.stock_data.get(symbol, {})
                writer.writerow({
                    'symbol': symbol,
                    'security': stock_info.get('Security', ''),
                    'sector': stock_info.get('GICS Sector', ''),
                    'buy_price': f"{pos['buy_price']:.2f}",
                    'current_price': f"{pos['current_price']:.2f}",
                    'quantity': f"{pos['quantity']:.4f}",
                    'invested': f"{pos['invested']:.2f}",
                    'current_value': f"{pos['current_value']:.2f}",
                    'gain_loss': f"{pos['gain_loss']:.2f}",
                    'pct_gain_loss': f"{pos['pct_gain_loss']:.2f}"
                })

        return True
    except Exception as e:
        print(f"Error writing summary: {e}")
        return False


def print_portfolio_report(portfolio: Portfolio):
    """Print a formatted portfolio report."""
    performance = portfolio.calculate_total_performance()

    print("\n" + "=" * 70)
    print(" PORTFOLIO SUMMARY")
    print("=" * 70)

    if not performance['positions']:
        print("No positions recorded.")
        return

    print(f"\n{'Position':<12} {'Buy Price':>12} {'Current':>12} {'Qty':>10} {'Invested':>12} {'Value':>12} {'P&L':>12} {'% P&L':>10}")
    print("-" * 92)

    for pos in performance['positions']:
        symbol = pos['symbol']
        stock_info = portfolio.stock_data.get(symbol, {})
        name = stock_info.get('Security', symbol)[:10]

        print(f"{symbol:<12} ${pos['buy_price']:>10.2f} ${pos['current_price']:>10.2f} "
              f"{pos['quantity']:>10.4f} ${pos['invested']:>10.2f} ${pos['current_value']:>10.2f} "
              f"${pos['gain_loss']:>10.2f} {pos['pct_gain_loss']:>9.2f}%")

    print("-" * 92)
    print(f"{'TOTAL':<12} {'':>12} {'':>12} {'':>10} ${performance['total_invested']:>10.2f} "
          f"${performance['total_value']:>10.2f} ${performance['total_gain_loss']:>10.2f} "
          f"{performance['pct_gain_loss']:>9.2f}%")
    print("=" * 70)


def main():
    """Main entry point for the portfolio tracker."""
    print("=" * 50)
    print("  PORTFOLIO TRACKER")
    print("=" * 50)

    csv_path = os.path.join(os.path.dirname(__file__), CSV_FILE)
    stock_data = load_stock_data(csv_path)

    if not stock_data:
        print("Error: Could not load stock data. Exiting.")
        return

    print(f"Loaded {len(stock_data)} stocks from database.")

    portfolio = Portfolio(stock_data)

    print("\nEnter stock positions (leave symbol empty to finish):")
    print("-" * 50)

    while True:
        symbol = input("\nTicker symbol: ").strip()
        if not symbol:
            break

        try:
            buy_price = float(input("Buy price: $"))
            quantity = float(input("Quantity: "))
        except ValueError:
            print("Invalid price or quantity. Please enter numbers.")
            continue

        if buy_price <= 0 or quantity <= 0:
            print("Price and quantity must be positive numbers.")
            continue

        if portfolio.add_position(symbol, buy_price, quantity):
            stock_info = get_stock_info(symbol, stock_data)
            if stock_info:
                print(f"Added: {stock_info['Security']} ({symbol}) - "
                      f"{quantity} shares @ ${buy_price:.2f}")

    if not portfolio.holdings:
        print("\nNo positions entered. Exiting.")
        return

    print("\n" + "=" * 50)
    print(" Current Market Prices (as of last buy price)")
    print("=" * 50)

    for symbol in portfolio.holdings:
        stock_info = get_stock_info(symbol, stock_data)
        if stock_info:
            pos = portfolio.holdings[symbol]
            pos['current_price'] = pos['buy_price']
            print(f"{symbol}: {stock_info['Security']}")

    print("\nWould you like to enter current market prices? (y/n)")
    response = input("> ").strip().lower()

    if response == 'y':
        for symbol in portfolio.holdings:
            try:
                price = float(input(f"\nCurrent price for {symbol}: $"))
                if price > 0:
                    portfolio.set_current_price(symbol, price)
            except ValueError:
                print(f"Invalid price for {symbol}, using buy price.")
                portfolio.set_current_price(symbol, portfolio.holdings[symbol]['buy_price'])

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print_portfolio_report(portfolio)

    summary_path = os.path.join(os.path.dirname(__file__), SUMMARY_FILE)
    if write_summary_csv(summary_path, portfolio, timestamp):
        print(f"\nSummary saved to: {summary_path}")


if __name__ == "__main__":
    main()