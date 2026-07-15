"""

Project: Stock Portfolio Tracker
Internship: CodeAlpha Python Programming Internship

Developed by:
Saleha Shahid
BS Electrical Engineering
University of Management and Technology (UMT)

Description:
A menu-driven stock portfolio tracker that allows users to manage
their investments, calculate portfolio value, track profit/loss,
and export reports in TXT or CSV format.




Note: for colored output, install colorama once with:
      pip install colorama
      The script still works fine without it (plain text mode).
"""

import csv
import json
import os
from datetime import datetime

# ------------------------------------------------------------
# Colors are optional. If colorama isn't installed, fall back
# to plain text so the app still runs normally.
# ------------------------------------------------------------
try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    class _NoColor:
        def __getattr__(self, name):
            return ""
    Fore = _NoColor()
    Style = _NoColor()

DATA_FILE = "portfolio_data.json"

# ------------------------------------------------------------
# Default market prices (per share, USD).

# you can update any price anytime via the menu to simulate that.
# ------------------------------------------------------------
DEFAULT_PRICES = {
    "AAPL": 180.00,
    "TSLA": 250.00,
    "GOOGL": 140.00,
    "MSFT": 420.00,
    "AMZN": 185.00,
    "META": 500.00,
    "NFLX": 680.00,
    "NVDA": 125.00,
    "JPM": 210.00,
    "V": 275.00,
    "WMT": 95.00,
    "DIS": 115.00,
    "KO": 68.00,
    "PEP": 172.00,
    "INTC": 32.00,
    "AMD": 165.00,
    "BA": 190.00,
    "ORCL": 145.00,
}


# ------------------------------------------------------------
# UI helpers
# ------------------------------------------------------------
def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def box(title, width=56, color=Fore.CYAN):
    print(color + "╔" + "═" * (width - 2) + "╗")
    print(color + "║" + title.center(width - 2) + "║")
    print(color + "╚" + "═" * (width - 2) + "╝" + Style.RESET_ALL)


def divider(width=56, char="─", color=Fore.LIGHTBLACK_EX):
    print(color + char * width + Style.RESET_ALL)


def success(msg):
    print(Fore.GREEN + "✔  " + msg + Style.RESET_ALL)


def warn(msg):
    print(Fore.YELLOW + "⚠  " + msg + Style.RESET_ALL)


def error(msg):
    print(Fore.RED + "✘  " + msg + Style.RESET_ALL)


def info(msg):
    print(Fore.CYAN + "ℹ  " + msg + Style.RESET_ALL)


# ------------------------------------------------------------
# Data persistence
# ------------------------------------------------------------
def load_data():
    """portfolio: {symbol: {qty, avg_price, current_price}}"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            warn("Saved data was corrupted, starting fresh.")
    return {}


def save_data(portfolio):
    with open(DATA_FILE, "w") as f:
        json.dump(portfolio, f, indent=2)


# ------------------------------------------------------------
# Core actions
# ------------------------------------------------------------
def get_price(symbol, portfolio):
    if symbol in portfolio:
        return portfolio[symbol]["current_price"]
    return DEFAULT_PRICES.get(symbol)


def add_stock(portfolio):
    symbol = input("\nStock symbol (e.g. AAPL): ").strip().upper()
    if not symbol:
        warn("Symbol cannot be empty.")
        return

    known_price = DEFAULT_PRICES.get(symbol)
    if known_price:
        info(f"Current listed price for {symbol}: ${known_price:.2f}")
        use_default = input("Use this price? (y/n): ").strip().lower() == "y"
    else:
        use_default = False

    if use_default:
        current_price = known_price
    else:
        current_price = read_positive_float(f"Enter current market price for {symbol}: $")
        if current_price is None:
            return

    qty = read_positive_int("Quantity to add: ")
    if qty is None:
        return

    avg_input = input("Your average buy price per share (Enter to skip): $").strip()
    buy_price = float(avg_input) if avg_input else current_price

    if symbol in portfolio:
        existing = portfolio[symbol]
        total_qty = existing["qty"] + qty
        # weighted average buy price
        weighted_avg = (
            (existing["qty"] * existing["avg_price"]) + (qty * buy_price)
        ) / total_qty
        existing["qty"] = total_qty
        existing["avg_price"] = round(weighted_avg, 2)
        existing["current_price"] = current_price
    else:
        portfolio[symbol] = {
            "qty": qty,
            "avg_price": round(buy_price, 2),
            "current_price": current_price,
        }

    save_data(portfolio)
    success(f"Added {qty} share(s) of {symbol}.")


def remove_stock(portfolio):
    if not portfolio:
        warn("Portfolio is empty.")
        return

    symbol = input("\nSymbol to remove/reduce: ").strip().upper()
    if symbol not in portfolio:
        error(f"'{symbol}' is not in your portfolio.")
        return

    qty = read_positive_int(
        f"Quantity to remove (you have {portfolio[symbol]['qty']}): "
    )
    if qty is None:
        return

    if qty >= portfolio[symbol]["qty"]:
        del portfolio[symbol]
        success(f"Removed all shares of {symbol}.")
    else:
        portfolio[symbol]["qty"] -= qty
        success(f"Removed {qty} share(s) of {symbol}.")

    save_data(portfolio)


def update_price(portfolio):
    if not portfolio:
        warn("Portfolio is empty.")
        return

    symbol = input("\nSymbol to update price for: ").strip().upper()
    if symbol not in portfolio:
        error(f"'{symbol}' is not in your portfolio.")
        return

    new_price = read_positive_float(f"New current price for {symbol}: $")
    if new_price is None:
        return

    portfolio[symbol]["current_price"] = new_price
    save_data(portfolio)
    success(f"{symbol} price updated to ${new_price:.2f}")


def read_positive_int(prompt):
    val = input(prompt).strip()
    if not val.isdigit() or int(val) <= 0:
        error("Please enter a valid positive whole number.")
        return None
    return int(val)


def read_positive_float(prompt):
    val = input(prompt).strip()
    try:
        f = float(val)
        if f <= 0:
            raise ValueError
        return round(f, 2)
    except ValueError:
        error("Please enter a valid positive number.")
        return None


# ------------------------------------------------------------
# Reporting
# ------------------------------------------------------------
def compute_rows(portfolio):
    """Returns list of dicts with all derived figures, plus totals."""
    rows = []
    total_value = 0.0
    total_cost = 0.0

    for symbol, d in portfolio.items():
        qty = d["qty"]
        price = d["current_price"]
        avg = d["avg_price"]
        value = qty * price
        cost = qty * avg
        pnl = value - cost
        pnl_pct = (pnl / cost * 100) if cost else 0

        rows.append({
            "symbol": symbol, "qty": qty, "price": price,
            "avg": avg, "value": value, "cost": cost,
            "pnl": pnl, "pnl_pct": pnl_pct,
        })
        total_value += value
        total_cost += cost

    rows.sort(key=lambda r: r["value"], reverse=True)
    return rows, total_value, total_cost


def view_portfolio(portfolio):
    if not portfolio:
        warn("\nYour portfolio is empty. Add a stock first.")
        return

    rows, total_value, total_cost = compute_rows(portfolio)
    total_pnl = total_value - total_cost
    total_pnl_pct = (total_pnl / total_cost * 100) if total_cost else 0

    box("PORTFOLIO OVERVIEW")
    header = f"{'Sym':<6}{'Qty':>5}{'Price':>10}{'Value':>12}{'P/L':>12}{'P/L %':>9}"
    print(Fore.WHITE + Style.BRIGHT + header)
    divider()

    for r in rows:
        pnl_color = Fore.GREEN if r["pnl"] >= 0 else Fore.RED
        sign = "+" if r["pnl"] >= 0 else ""
        line = (f"{r['symbol']:<6}{r['qty']:>5}{r['price']:>10.2f}"
                f"{r['value']:>12.2f}")
        print(line, end="")
        print(pnl_color + f"{sign}{r['pnl']:>11.2f}{sign}{r['pnl_pct']:>7.1f}%"
              + Style.RESET_ALL)

    divider()
    total_color = Fore.GREEN if total_pnl >= 0 else Fore.RED
    sign = "+" if total_pnl >= 0 else ""
    print(Style.BRIGHT + f"{'TOTAL VALUE:':<23}${total_value:,.2f}")
    print(Style.BRIGHT + f"{'TOTAL COST BASIS:':<23}${total_cost:,.2f}")
    print(total_color + Style.BRIGHT +
          f"{'TOTAL P/L:':<23}{sign}${total_pnl:,.2f}  ({sign}{total_pnl_pct:.1f}%)"
          + Style.RESET_ALL)
    divider()

    show_allocation_chart(rows, total_value)


def show_allocation_chart(rows, total_value):
    if total_value <= 0:
        return
    print(Fore.CYAN + "\nAllocation:" + Style.RESET_ALL)
    bar_width = 30
    for r in rows:
        pct = r["value"] / total_value
        filled = int(pct * bar_width)
        bar = "█" * filled + "░" * (bar_width - filled)
        print(f"  {r['symbol']:<6} {Fore.CYAN}{bar}{Style.RESET_ALL} {pct*100:5.1f}%")
    print()


def save_report(portfolio):
    if not portfolio:
        warn("Portfolio is empty, nothing to save.")
        return

    rows, total_value, total_cost = compute_rows(portfolio)
    total_pnl = total_value - total_cost
    fmt = input("Save as 'txt' or 'csv': ").strip().lower()
    fmt = fmt if fmt in ("txt", "csv") else "txt"
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    if fmt == "csv":
        filename = f"portfolio_report_{timestamp}.csv"
        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Symbol", "Qty", "Avg Buy", "Current Price",
                              "Value", "Cost Basis", "P/L", "P/L %"])
            for r in rows:
                writer.writerow([r["symbol"], r["qty"], r["avg"], r["price"],
                                  round(r["value"], 2), round(r["cost"], 2),
                                  round(r["pnl"], 2), round(r["pnl_pct"], 2)])
            writer.writerow([])
            writer.writerow(["TOTAL", "", "", "", round(total_value, 2),
                              round(total_cost, 2), round(total_pnl, 2), ""])
    else:
        filename = f"portfolio_report_{timestamp}.txt"
        with open(filename, "w") as f:
            f.write("STOCK PORTFOLIO REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n")
            f.write(f"{'Sym':<6}{'Qty':>5}{'Avg':>10}{'Price':>10}"
                    f"{'Value':>12}{'P/L':>12}\n")
            f.write("-" * 60 + "\n")
            for r in rows:
                f.write(f"{r['symbol']:<6}{r['qty']:>5}{r['avg']:>10.2f}"
                        f"{r['price']:>10.2f}{r['value']:>12.2f}{r['pnl']:>12.2f}\n")
            f.write("-" * 60 + "\n")
            f.write(f"TOTAL VALUE: ${total_value:,.2f}\n")
            f.write(f"TOTAL COST:  ${total_cost:,.2f}\n")
            f.write(f"TOTAL P/L:   ${total_pnl:,.2f}\n")

    success(f"Report saved as: {filename}")


# ------------------------------------------------------------
# Welcome screen
# ------------------------------------------------------------
def show_welcome_screen():
    clear_screen()
    art = r"""
        ______  __  ______  ______ __ __
       / __/ /_/ /_/ __  \ / ____// //_/
      _\ \/ __/ __/ /_/ / / /___ / ,<
     /___/\__/\__/\____/  \____//_/|_|

     P O R T F O L I O   T R A C K E R
"""
    print(Fore.MAGENTA + Style.BRIGHT + art + Style.RESET_ALL)
    box("Welcome, Investor! 💹", color=Fore.CYAN)
    print(Fore.WHITE + """
  Track your holdings, watch your profit & loss update
  live, and see your portfolio allocation at a glance —
  all from your terminal.
""" + Style.RESET_ALL)
    divider()
    print(Fore.YELLOW + "  Tip: your data is saved automatically between sessions."
          + Style.RESET_ALL)
    divider()
    input(Fore.GREEN + "\n  Press Enter to launch your dashboard..." + Style.RESET_ALL)


# ------------------------------------------------------------
# Available stocks list
# ------------------------------------------------------------
def show_available_stocks():
    box("AVAILABLE STOCKS", color=Fore.CYAN)
    print(Fore.WHITE + Style.BRIGHT + f"\n  {'Code':<8}{'Listed Price':>14}"
          + Style.RESET_ALL)
    divider()
    for symbol, price in sorted(DEFAULT_PRICES.items()):
        print(f"  {symbol:<8}${price:>12.2f}")
    divider()
    print(Fore.YELLOW +
          "\n  Note: you can also add a stock not on this list — you'll just"
          "\n  be asked to enter its current market price manually."
          + Style.RESET_ALL)


# ------------------------------------------------------------
# Menu
# ------------------------------------------------------------
def show_menu():
    print()
    box("STOCK PORTFOLIO TRACKER", color=Fore.MAGENTA)
    print(Fore.WHITE + """
  [1] View available stocks & codes
  [2] Add / Buy a stock
  [3] Remove / Sell a stock
  [4] Update a stock's current price
  [5] View portfolio & allocation chart
  [6] Save report (.txt / .csv)
  [7] Exit
""" + Style.RESET_ALL)


def main():
    show_welcome_screen()
    portfolio = load_data()

    while True:
        show_menu()
        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            show_available_stocks()
        elif choice == "2":
            add_stock(portfolio)
        elif choice == "3":
            remove_stock(portfolio)
        elif choice == "4":
            update_price(portfolio)
        elif choice == "5":
            view_portfolio(portfolio)
        elif choice == "6":
            save_report(portfolio)
        elif choice == "7":
            save_data(portfolio)
            info("Your portfolio is saved locally in portfolio_data.json.")
            print(Fore.MAGENTA + "\nThanks for using the Stock Portfolio Tracker! 📈\n"
                  + Style.RESET_ALL)
            break
        else:
            error("Please choose a number from 1 to 7.")

        input(Fore.LIGHTBLACK_EX + "\nPress Enter to continue..." + Style.RESET_ALL)
        clear_screen()


if __name__ == "__main__":
    main()
