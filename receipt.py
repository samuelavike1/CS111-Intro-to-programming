"""
W05 Project: Grocery Store — Final (with enhancements)
Enhancements beyond the base requirements:
1) New Year Countdown: prints days until New Year at bottom of receipt.
2) Return-by Date: prints a "return by" date that is 9:00 PM 30 days from now.
3) BOGO 50% off for product D083 (1 cup yogurt). Receipt shows discount line.
4) Random Coupon: prints a coupon for one of the ordered products.

Base Requirements:
- Reads products.csv into a dictionary with keys = product numbers.
- Reads request.csv, prints each line "name: qty @ price".
- Prints # items, subtotal, 6% sales tax, total.
- Prints store name, thank-you, current date/time.
- Handles FileNotFoundError, PermissionError, and KeyError.
"""

from __future__ import annotations

import csv
from pathlib import Path
from datetime import datetime, timedelta
import random

STORE_NAME = "Inkom Emporium"
PRODUCT_NUM_INDEX = 0
SALES_TAX_RATE = 0.06
BOGO50_ID = "D083"  # 1 cup yogurt


def read_dictionary(filename: str, key_column_index: int) -> dict[str, list]:
    """
    Read rows from a CSV file into a compound dictionary.
    The key is taken from column `key_column_index`.
    The value is a list consisting of [name, price] (price as float).
    The CSV's first row is treated as headers.
    """
    products: dict[str, list] = {}
    with open(filename, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)  # skip header row
        for row in reader:
            if not row:
                continue
            key = row[key_column_index].strip()
            name = row[1].strip()
            price = float(row[2])
            products[key] = [name, price]
    return products


def format_money(value: float) -> str:
    return f"{value:.2f}"


def compute_bogo50_discount(product_id: str, qty: int, price: float) -> float:
    """BOGO half-off for D083: every second item is 50% off."""
    if product_id != BOGO50_ID or qty <= 1:
        return 0.0
    half_price_items = qty // 2
    return half_price_items * price * 0.5


def main():
    products_file = Path("products.csv")
    request_file = Path("request.csv")

    try:
        products_dict = read_dictionary(str(products_file), PRODUCT_NUM_INDEX)

        print(STORE_NAME)

        total_items = 0
        subtotal = 0.0
        total_discount = 0.0
        ordered_products_for_coupon: list[str] = []

        with open(request_file, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader, None)  # skip header row
            for row in reader:
                if not row:
                    continue
                prod_num = row[0].strip()
                qty = int(row[1])

                # Allow KeyError to raise so the except block prints the required message
                name, price = products_dict[prod_num]

                line_discount = compute_bogo50_discount(prod_num, qty, price)
                line_total = qty * price - line_discount

                print(f"{name}: {qty} @ {price:.2f}")
                if line_discount > 0:
                    print(f"  BOGO 50% off applied: -{format_money(line_discount)}")

                total_items += qty
                subtotal += line_total
                total_discount += line_discount
                ordered_products_for_coupon.append(prod_num)

        print(f"Number of Items: {total_items}")
        print(f"Subtotal: {format_money(subtotal)}")

        sales_tax = subtotal * SALES_TAX_RATE
        total = subtotal + sales_tax

        print(f"Sales Tax: {format_money(sales_tax)}")
        print(f"Total: {format_money(total)}")
        print(f"Thank you for shopping at the {STORE_NAME}.")
        # Match sample: e.g., "Wed Nov  4 05:10:30 2020"
        print(datetime.now().ctime())

        # ----- Enhancements -----
        # Days until New Year
        today = datetime.now().date()
        new_year = datetime(today.year + 1, 1, 1).date()
        days_to_new_year = (new_year - today).days
        print(f"Days until New Year Sale: {days_to_new_year}")

        # Return-by date: 30 days, 9:00 PM
        return_dt = (datetime.now() + timedelta(days=30)).replace(hour=21, minute=0, second=0, microsecond=0)
        print(f"Return by: {return_dt.ctime()}")

        # Random coupon for one ordered product
        if ordered_products_for_coupon:
            prod_id = random.choice(ordered_products_for_coupon)
            prod_name = products_dict[prod_id][0]
            print(f"Coupon: Save 10% on your next {prod_name}! Code: SAVE10")

    except FileNotFoundError as err:
        print("Error: missing file")
        print(err)
    except PermissionError as err:
        print("Error: permission denied")
        print(err)
    except KeyError as err:
        print("Error: unknown product ID in the request.csv file")
        print(err)


if __name__ == "__main__":
    main()
