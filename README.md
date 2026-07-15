# 📈 Stock Portfolio Tracker

A menu-driven Stock Portfolio Tracker developed in Python as part of the **CodeAlpha Python Programming Internship**.

This application helps users manage their stock investments by adding, removing, and updating stock holdings while calculating portfolio value and profit/loss. It also allows exporting reports in TXT or CSV format and automatically saves portfolio data between sessions.

---

## ✨ Features

- 📊 View available stocks and their prices
- ➕ Add (buy) stocks
- ➖ Remove (sell) stocks
- 💹 Update stock prices
- 📈 Calculate total portfolio value
- 💰 Track profit and loss (per stock and overall)
- 📉 Visual portfolio allocation chart (ASCII bar chart)
- 📂 Automatic portfolio data saving using JSON
- 📄 Export portfolio reports in TXT or CSV format
- 🎨 Optional colored terminal interface (works without Colorama as well)
- ✅ Input validation and user-friendly menu

---

## 🛠️ Technologies Used

- Python 3
- JSON
- CSV
- Datetime
- OS Module
- Colorama (Optional)

---

## 📂 Project Structure

```text
CodeAlpha_StockPortfolioTracker/
│── stock_portfolio_tracker.py
│── README.md
│── .gitignore
```

> Note: `portfolio_data.json` is created automatically the first time you run the app (it stores your personal portfolio data). It is not included in the repository — see `.gitignore`.

---

## ▶️ How to Run

1. Make sure Python 3 is installed.
2. Download or clone this repository.
3. Open the project folder in your terminal.
4. Run the following command:

```bash
python stock_portfolio_tracker.py
```

**Optional:** Install Colorama for a colored terminal interface.

```bash
pip install colorama
```

The application also works correctly without Colorama (plain text mode).

---

## 🎯 Learning Outcomes

This project demonstrates the use of:

- Dictionaries
- Functions
- Loops
- Conditional Statements
- File Handling (JSON & CSV)
- Exception Handling
- Modular Programming
- User Input Validation

---

## 👩‍💻 Developed By

**Saleha Shahid**
BS Electrical Engineering
University of Management and Technology (UMT)

---

## 📌 Internship

CodeAlpha – Python Programming Internship
