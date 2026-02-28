import os
import sys
import random
from datetime import datetime, timedelta

# Ensure we're using the project's models and db
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dao import SaleDAO, SellerDAO
from models import Sale

def create_mock_sales():
    sellers = SellerDAO.get_all(include_inactive=False)
    
    if not sellers:
        print("No active sellers found. Please create at least one seller first.")
        return

    payment_methods = ["cash", "pix", "debit", "credit"]
    
    start_date = datetime(2026, 1, 1)
    end_date = datetime(2026, 2, 26)
    
    current_date = start_date
    sales_created = 0
    
    while current_date <= end_date:
        for _ in range(10):  # 10 sales per day
            # Random time between 9 AM and 6 PM
            hour = random.randint(9, 17)
            minute = random.randint(0, 59)
            second = random.randint(0, 59)
            
            sale_time = current_date.replace(hour=hour, minute=minute, second=second)
            
            # Random amount between R$ 10,00 and R$ 500,00
            amount = round(random.uniform(10.0, 500.0), 2)
            
            seller = random.choice(sellers)
            payment_method = random.choice(payment_methods)
            
            # 5% chance of being reversed
            status = "estornado" if random.random() < 0.05 else "ativo"
            
            # 30% chance of having a customer name
            customer_name = f"Cliente {random.randint(1, 100)}" if random.random() < 0.3 else ""
            
            # Temporarily bypass the DAO's auto-datetime by overriding the SQLite execute in SaleDAO, 
            # or just creating the sale with hardcoded query. Given it's a test, let's use sqlite3 directly but using the correct path.
            pass
            
        current_date += timedelta(days=1)

import sqlite3
from database import DB_PATH

def create_mock_sales_direct():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM sellers WHERE is_active = 1")
    sellers = [row[0] for row in cursor.fetchall()]
    
    if not sellers:
        print("No active sellers found. Please create at least one seller first.")
        return

    # Delete previous mock sales so we don't pollute the db
    cursor.execute("DELETE FROM sales WHERE observation = 'Gerado automaticamente para teste'")

    payment_methods = ["dinheiro", "pix", "debito", "credito", "boleto"]
    
    start_date = datetime(2026, 1, 1)
    end_date = datetime(2026, 2, 26)
    
    current_date = start_date
    sales_created = 0
    
    while current_date <= end_date:
        for _ in range(10):  # 10 sales per day
            hour = random.randint(9, 17)
            minute = random.randint(0, 59)
            second = random.randint(0, 59)
            
            sale_time = current_date.replace(hour=hour, minute=minute, second=second)
            
            amount = round(random.uniform(10.0, 500.0), 2)
            seller_id = random.choice(sellers)
            payment_method = random.choice(payment_methods)
            
            status = "estornado" if random.random() < 0.05 else "ativo"
            customer_name = f"Cliente {random.randint(1, 100)}" if random.random() < 0.3 else ""
            
            cursor.execute('''
                INSERT INTO sales (
                    seller_id, amount, payment_method, 
                    customer_name, customer_cpf, customer_phone, 
                    observation, status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                seller_id, amount, payment_method,
                customer_name, "", "",
                "Gerado automaticamente para teste", status,
                sale_time.strftime("%Y-%m-%d %H:%M:%S"),
                sale_time.strftime("%Y-%m-%d %H:%M:%S")
            ))
            sales_created += 1
            
        current_date += timedelta(days=1)
        
    conn.commit()
    conn.close()
    print(f"Sucesso! {sales_created} vendas fictícias foram criadas.")

if __name__ == "__main__":
    create_mock_sales_direct()
