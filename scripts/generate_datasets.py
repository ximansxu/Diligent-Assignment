from __future__ import annotations

import random
from pathlib import Path

import pandas as pd
from faker import Faker


def generate_users(fake: Faker, count: int) -> pd.DataFrame:
    users = []
    for user_id in range(1, count + 1):
        full_name = fake.name()
        email = fake.unique.email()
        city = fake.city()
        users.append(
            {
                "user_id": user_id,
                "name": full_name,
                "email": email,
                "city": city,
            }
        )
    return pd.DataFrame(users)


def generate_products(fake: Faker, count: int) -> pd.DataFrame:
    categories = [
        "Electronics",
        "Home & Kitchen",
        "Apparel",
        "Beauty",
        "Sports",
        "Toys",
        "Grocery",
    ]
    products = []
    for product_id in range(1, count + 1):
        category = random.choice(categories)
        product_name = fake.catch_phrase()
        price = round(random.uniform(9.99, 299.99), 2)
        products.append(
            {
                "product_id": product_id,
                "product_name": product_name,
                "category": category,
                "price": price,
            }
        )
    return pd.DataFrame(products)


def generate_orders(fake: Faker, user_ids: list[int], count: int) -> pd.DataFrame:
    orders = []
    for order_id in range(1, count + 1):
        user_id = random.choice(user_ids)
        order_date = fake.date_time_between(start_date="-6M", end_date="now")
        total_amount = round(random.uniform(25.0, 750.0), 2)
        orders.append(
            {
                "order_id": order_id,
                "user_id": user_id,
                "order_date": order_date.strftime("%Y-%m-%d %H:%M:%S"),
                "total_amount": total_amount,
            }
        )
    return pd.DataFrame(orders)


def generate_order_items(order_ids: list[int], product_ids: list[int], count: int) -> pd.DataFrame:
    order_items = []
    for order_item_id in range(1, count + 1):
        order_id = random.choice(order_ids)
        product_id = random.choice(product_ids)
        quantity = random.randint(1, 4)
        order_items.append(
            {
                "order_item_id": order_item_id,
                "order_id": order_id,
                "product_id": product_id,
                "quantity": quantity,
            }
        )
    return pd.DataFrame(order_items)


def generate_payments(order_ids: list[int], count: int) -> pd.DataFrame:
    payment_methods = ["credit_card", "debit_card", "paypal", "gift_card"]
    statuses = ["completed", "pending", "failed"]
    payments = []
    samples = random.sample(order_ids, k=count) if count <= len(order_ids) else random.choices(order_ids, k=count)
    for payment_id, order_id in enumerate(samples, start=1):
        amount = round(random.uniform(20.0, 800.0), 2)
        payment_method = random.choice(payment_methods)
        status = random.choices(statuses, weights=[0.8, 0.15, 0.05], k=1)[0]
        payments.append(
            {
                "payment_id": payment_id,
                "order_id": order_id,
                "amount": amount,
                "payment_method": payment_method,
                "status": status,
            }
        )
    return pd.DataFrame(payments)


def main() -> None:
    random.seed(2025)
    fake = Faker()
    fake.seed_instance(2025)

    data_dir = Path("data")
    data_dir.mkdir(parents=True, exist_ok=True)

    user_count = 80
    product_count = 60
    order_count = 85
    order_item_count = 95
    payment_count = 80

    users_df = generate_users(fake, user_count)
    products_df = generate_products(fake, product_count)
    orders_df = generate_orders(fake, users_df["user_id"].tolist(), order_count)
    order_items_df = generate_order_items(orders_df["order_id"].tolist(), products_df["product_id"].tolist(), order_item_count)
    payments_df = generate_payments(orders_df["order_id"].tolist(), payment_count)

    users_df.to_csv(data_dir / "users.csv", index=False)
    products_df.to_csv(data_dir / "products.csv", index=False)
    orders_df.to_csv(data_dir / "orders.csv", index=False)
    order_items_df.to_csv(data_dir / "order_items.csv", index=False)
    payments_df.to_csv(data_dir / "payments.csv", index=False)

    print(f"Synthetic datasets saved to {data_dir.resolve()}")


if __name__ == "__main__":
    main()

