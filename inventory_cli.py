
# ==========================================
# INVENTORY MANAGEMENT SYSTEM
# ==========================================
from datetime import datetime
import csv
import os

from database import SessionLocal

from inventory.services import (
    SupplierService,
    ProductService,
    StockService,
    ReportService
)
from schemas import (
    SupplierCreate,
    SupplierUpdate,
    ProductCreate,
    ProductUpdate
)

from models import Product, Transaction

# ==========================================
# SUPPLIER MANAGEMENT
# ==========================================

def display_supplier(supplier):

    print("\n----- SUPPLIER DETAILS -----")
    print("ID:", supplier.id)
    print("Name:", supplier.name)
    print("Email:", supplier.email)
    print("Phone:", supplier.phone)
    print("Address:", supplier.address)
    print("----------------------------")


def add_supplier():

    db = SessionLocal()

    try:
        print("\n--- ADD NEW SUPPLIER ---")

        name = input("Enter supplier name: ").strip()
        email = input("Enter email (optional): ").strip()
        phone = input("Enter phone number: ").strip()
        address = input("Enter address (optional): ").strip()

        supplier_data = SupplierCreate(
            name=name,
            email=email or None,
            phone=phone,
            address=address or None
        )

        supplier = SupplierService.create_supplier(
            db, supplier_data
        )

        print("\nSupplier added successfully!")
        display_supplier(supplier)

    except Exception as error:
        db.rollback()
        print("\nError:", error)

    finally:
        db.close()


def view_suppliers():

    db = SessionLocal()

    try:
        suppliers = SupplierService.get_all_suppliers(db)

        if not suppliers:
            print("\nNo suppliers found.")
            return

        print("\n========== ALL SUPPLIERS ==========")

        for supplier in suppliers:
            display_supplier(supplier)

    except Exception as error:
        print("Error:", error)

    finally:
        db.close()


def search_supplier():

    db = SessionLocal()

    try:
        supplier_id = int(input("Enter supplier ID: "))

        supplier = SupplierService.get_supplier(
            db, supplier_id
        )

        display_supplier(supplier)

    except Exception as error:
        print("\nError:", error)

    finally:
        db.close()


def update_supplier():

    db = SessionLocal()

    try:
        supplier_id = int(
            input("Enter supplier ID to update: ")
        )

        supplier = SupplierService.get_supplier(
            db, supplier_id
        )

        display_supplier(supplier)

        print("\nLeave a field blank to keep its old value.")

        name = input("New name: ").strip()
        email = input("New email: ").strip()
        phone = input("New phone: ").strip()
        address = input("New address: ").strip()

        update_data = {}

        if name:
            update_data["name"] = name

        if email:
            update_data["email"] = email

        if phone:
            update_data["phone"] = phone

        if address:
            update_data["address"] = address

        if not update_data:
            print("No changes entered.")
            return

        supplier_data = SupplierUpdate(**update_data)

        updated_supplier = SupplierService.update_supplier(
            db,
            supplier_id,
            supplier_data
        )

        print("\nSupplier updated successfully!")
        display_supplier(updated_supplier)

    except Exception as error:
        db.rollback()
        print("\nError:", error)

    finally:
        db.close()


def delete_supplier():

    db = SessionLocal()

    try:
        supplier_id = int(
            input("Enter supplier ID to delete: ")
        )

        supplier = SupplierService.get_supplier(
            db, supplier_id
        )

        print("\nSupplier:", supplier.name)

        confirmation = input(
            "Are you sure you want to delete? (yes/no): "
        ).strip().lower()

        if confirmation == "yes":

            result = SupplierService.delete_supplier(
                db, supplier_id
            )

            print(result["message"])

        else:
            print("Delete operation cancelled.")

    except Exception as error:
        db.rollback()
        print("\nError:", error)

    finally:
        db.close()


def supplier_menu():

    while True:

        print("\n===================================")
        print("       SUPPLIER MANAGEMENT")
        print("===================================")

        print("1. Add Supplier")
        print("2. View All Suppliers")
        print("3. Search Supplier")
        print("4. Update Supplier")
        print("5. Delete Supplier")
        print("6. Back to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_supplier()

        elif choice == "2":
            view_suppliers()

        elif choice == "3":
            search_supplier()

        elif choice == "4":
            update_supplier()

        elif choice == "5":
            delete_supplier()

        elif choice == "6":
            break

        else:
            print("Invalid choice. Please try again.")


# ==========================================
# PRODUCT MANAGEMENT
# ==========================================

def display_product(product):

    print("\n---------- PRODUCT DETAILS ----------")
    print("ID          :", product.id)
    print("Product Code:", product.product_code)
    print("Name        :", product.name)
    print("Category    :", product.category)
    print("Price       :", product.price)
    print("Quantity    :", product.quantity)
    print("Supplier ID :", product.supplier_id)
    print("-------------------------------------")


def add_product():

    db = SessionLocal()

    try:
        print("\n--- ADD PRODUCT ---")

        product_code = input("Enter product code: ").strip()
        name = input("Enter product name: ").strip()
        category = input("Enter category: ").strip()
        price = float(input("Enter price: "))
        quantity = int(input("Enter quantity: "))
        supplier_id = int(input("Enter supplier ID: "))

        product_data = ProductCreate(
            product_code=product_code,
            name=name,
            category=category,
            price=price,
            quantity=quantity,
            supplier_id=supplier_id
        )

        product = ProductService.create_product(
            db, product_data
        )

        print("\nProduct added successfully!")
        display_product(product)

    except Exception as error:
        db.rollback()
        print("\nError:", error)

    finally:
        db.close()


def view_products():

    db = SessionLocal()

    try:
        products = ProductService.get_all_products(db)

        if not products:
            print("\nNo products found.")
            return

        print("\n========== ALL PRODUCTS ==========")

        for product in products:
            display_product(product)

    except Exception as error:
        print("Error:", error)

    finally:
        db.close()


def search_product():

    db = SessionLocal()

    try:
        product_id = int(input("Enter product ID: "))

        product = ProductService.get_product(
            db, product_id
        )

        display_product(product)

    except Exception as error:
        print("\nError:", error)

    finally:
        db.close()


def advanced_product_search():
    db = SessionLocal()

    try:
        print("\n========== ADVANCED PRODUCT SEARCH ==========")
        print("Leave any field empty if you don't want to use that filter.")

        name = input("\nEnter Product Name: ").strip()
        category = input("Enter Category: ").strip()

        min_price_input = input("Enter Minimum Price: ").strip()
        max_price_input = input("Enter Maximum Price: ").strip()

        min_price = None
        max_price = None

        if min_price_input:
            min_price = float(min_price_input)

            if min_price < 0:
                print("Minimum price cannot be negative.")
                return

        if max_price_input:
            max_price = float(max_price_input)

            if max_price < 0:
                print("Maximum price cannot be negative.")
                return

        if min_price is not None and max_price is not None:
            if min_price > max_price:
                print("Minimum price cannot be greater than maximum price.")
                return

        products = ProductService.search_products(
            db,
            name=name or None,
            category=category or None,
            min_price=min_price,
            max_price=max_price
        )

        print("\n========== SEARCH RESULTS ==========")

        if not products:
            print("No matching products found.")
            return

        for product in products:
            display_product(product)

        print("\nTotal matching products:", len(products))

    except ValueError as error:
        print("Invalid input:", error)

    except Exception as error:
        print("Error:", error)

    finally:
        db.close()



def import_products_from_csv():
    db = SessionLocal()
    success_count = 0
    error_count = 0

    try:
        print("\n========== CSV PRODUCT IMPORT ==========")

        file_path = input(
            "Enter CSV file path (default: products.csv): "
        ).strip()

        if not file_path:
            file_path = "products.csv"

        if not os.path.isfile(file_path):
            print("CSV file not found:", os.path.abspath(file_path))
            return

        print("Reading file:", os.path.abspath(file_path))

        with open(
            file_path,
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.reader(file)

            # Skip blank lines and find the actual header
            header = None

            for row in reader:
                if row and any(value.strip() for value in row):
                    header = row
                    break

            if not header:
                print("CSV file has no header.")
                return

            header = [column.strip() for column in header]

            required_columns = [
                "product_code",
                "name",
                "category",
                "price",
                "quantity",
                "supplier_id"
            ]

            print("Detected columns:", header)

            if not all(column in header for column in required_columns):
                print("Invalid CSV header.")
                print("Required columns:", required_columns)
                return

            column_indexes = {
                column: header.index(column)
                for column in required_columns
            }

            for row_number, row in enumerate(reader, start=2):

                if not row or not any(value.strip() for value in row):
                    continue

                try:
                    product_data = ProductCreate(
                        product_code=row[column_indexes["product_code"]].strip(),
                        name=row[column_indexes["name"]].strip(),
                        category=row[column_indexes["category"]].strip(),
                        price=float(row[column_indexes["price"]]),
                        quantity=int(row[column_indexes["quantity"]]),
                        supplier_id=int(row[column_indexes["supplier_id"]])
                    )

                    product = ProductService.create_product(
                        db, product_data
                    )

                    success_count += 1
                    print(
                        f"Row {row_number}: "
                        f"{product.name} imported successfully."
                    )

                except Exception as error:
                    db.rollback()
                    error_count += 1
                    print(
                        f"Row {row_number}: Import failed - {error}"
                    )

        print("\n========== IMPORT SUMMARY ==========")
        print("Successfully imported:", success_count)
        print("Failed rows:", error_count)

    except Exception as error:
        db.rollback()
        print("CSV Import Error:", error)

    finally:
        db.close()




def update_product():

    db = SessionLocal()

    try:
        product_id = int(
            input("Enter product ID to update: ")
        )

        product = ProductService.get_product(
            db, product_id
        )

        display_product(product)

        print("\nLeave a field blank to keep existing values.")

        name = input("New name: ").strip()
        category = input("New category: ").strip()
        price = input("New price: ").strip()
        quantity = input("New quantity: ").strip()
        supplier_id = input("New supplier ID: ").strip()

        update_data = {}

        if name:
            update_data["name"] = name

        if category:
            update_data["category"] = category

        if price:
            update_data["price"] = float(price)

        if quantity:
            update_data["quantity"] = int(quantity)

        if supplier_id:
            update_data["supplier_id"] = int(supplier_id)

        if not update_data:
            print("No changes entered.")
            return

        product_data = ProductUpdate(**update_data)

        updated_product = ProductService.update_product(
            db,
            product_id,
            product_data
        )

        print("\nProduct updated successfully!")
        display_product(updated_product)

    except Exception as error:
        db.rollback()
        print("\nError:", error)

    finally:
        db.close()


def delete_product():

    db = SessionLocal()

    try:
        product_id = int(
            input("Enter product ID to delete: ")
        )

        result = ProductService.delete_product(
            db, product_id
        )

        print(result["message"])

    except Exception as error:
        db.rollback()
        print("\nError:", error)

    finally:
        db.close()



def product_menu():

    while True:

        print("\n========== PRODUCT MANAGEMENT ==========")

        print("1. Add Product")
        print("2. View All Products")
        print("3. Search Product by ID")
        print("4. Advanced Product Search")
        print("5. Import Products from CSV")
        print("6. Update Product")
        print("7. Delete Product")
        print("8. Back to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_product()

        elif choice == "2":
            view_products()

        elif choice == "3":
            search_product()

        elif choice == "4":
            advanced_product_search()

        elif choice == "5":
            import_products_from_csv()

        elif choice == "6":
            update_product()

        elif choice == "7":
            delete_product()

        elif choice == "8":
            break

        else:
            print("Invalid choice. Please try again.")


# ==========================================
# STOCK MANAGEMENT
# ==========================================

def stock_in():

    db = SessionLocal()

    try:
        print("\n========== STOCK IN ==========")

        product_id = int(input("Enter product ID: "))
        quantity = int(input("Enter quantity received: "))

        product, transaction = StockService.stock_in(
            db,
            product_id,
            quantity
        )

        print("\nStock IN successful!")
        print("Product Name:", product.name)
        print("Added Quantity:", quantity)
        print("Available Stock:", product.quantity)
        print("Transaction ID:", transaction.id)

    except Exception as error:
        db.rollback()
        print("\nError:", error)

    finally:
        db.close()


def stock_out():

    db = SessionLocal()

    try:
        print("\n========== STOCK OUT ==========")

        product_id = int(input("Enter product ID: "))
        quantity = int(input("Enter quantity to remove: "))

        product, transaction = StockService.stock_out(
            db,
            product_id,
            quantity
        )

        print("\nStock OUT successful!")
        print("Product Name:", product.name)
        print("Removed Quantity:", quantity)
        print("Remaining Stock:", product.quantity)
        print("Transaction ID:", transaction.id)

    except Exception as error:
        db.rollback()
        print("\nError:", error)

    finally:
        db.close()


def stock_menu():

    while True:

        print("\n========== STOCK MANAGEMENT ==========")

        print("1. Stock IN")
        print("2. Stock OUT")
        print("3. Back to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            stock_in()

        elif choice == "2":
            stock_out()

        elif choice == "3":
            break

        else:
            print("Invalid choice. Please try again.")


# ==========================================
# LOW STOCK REPORT
# ==========================================

def low_stock_report():

    db = SessionLocal()

    try:
        print("\n========== LOW STOCK REPORT ==========")

        products = ReportService.get_low_stock_products(db)

        if not products:
            print("\nAll products have sufficient stock.")
            return

        for product in products:

            print("\n-----------------------------------")
            print("Product ID:", product.id)
            print("Product Code:", product.product_code)
            print("Product Name:", product.name)
            print("Category:", product.category)
            print("Available Quantity:", product.quantity)
            print("Supplier ID:", product.supplier_id)
            print("-----------------------------------")

        print("\nTotal low-stock products:", len(products))

    except Exception as error:
        print("Error:", error)

    finally:
        db.close()


def daily_transaction_report():
    db = SessionLocal()

    try:
        print("\n========== DAILY TRANSACTION REPORT ==========")

        date_input = input(
            "Enter report date (YYYY-MM-DD): "
        ).strip()

        try:
            report_date = datetime.strptime(
                date_input, "%Y-%m-%d"
            ).date()

        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD.")
            return

        report = ReportService.get_daily_transaction_report(
            db, report_date
        )

        transactions = report["transactions"]

        if not transactions:
            print("\nNo transactions found for this date.")
            return

        print("\nReport Date:", report_date)
        print("-" * 75)

        print(
            f"{'ID':<8}"
            f"{'Product':<22}"
            f"{'Type':<12}"
            f"{'Quantity':<12}"
            f"{'Transaction Date':<20}"
        )

        print("-" * 75)

        for transaction, product_name in transactions:
            print(
                f"{transaction.id:<8}"
                f"{product_name:<22}"
                f"{transaction.transaction_type:<12}"
                f"{transaction.quantity:<12}"
                f"{str(transaction.transaction_date):<20}"
            )

        print("-" * 75)

        print(
            "Total Stock IN:",
            report["total_stock_in"]
        )

        print(
            "Total Stock OUT:",
            report["total_stock_out"]
        )

        print(
            "Net Stock Movement:",
            report["total_stock_in"] - report["total_stock_out"]
        )

    except Exception as error:
        print("Daily Report Error:", error)

    finally:
        db.close()

# ==========================================
# CSV EXPORT
# ==========================================

def export_products_csv():

    db = SessionLocal()

    try:
        print("\n--- EXPORT PRODUCTS TO CSV ---")

        products = db.query(Product).all()

        if not products:
            print("No products available to export.")
            return

        filename = "products_export.csv"

        with open(filename, mode="w", newline="", encoding="utf-8") as file:

            writer = csv.writer(file)

            writer.writerow([
                "product_code",
                "name",
                "category",
                "price",
                "quantity",
                "supplier_id"
            ])

            for product in products:

                writer.writerow([
                    product.product_code,
                    product.name,
                    product.category,
                    product.price,
                    product.quantity,
                    product.supplier_id
                ])

        print("\nProducts exported successfully!")
        print("File Name:", filename)
        print("Total Products Exported:", len(products))

    except Exception as error:
        print("Product Export Error:", error)

    finally:
        db.close()


def export_transactions_csv():

    db = SessionLocal()

    try:
        print("\n--- EXPORT TRANSACTIONS TO CSV ---")

        transactions = (
            db.query(Transaction)
            .order_by(Transaction.transaction_date.asc())
            .all()
        )

        if not transactions:
            print("No transactions available to export.")
            return

        filename = "transactions_export.csv"

        with open(filename, mode="w", newline="", encoding="utf-8") as file:

            writer = csv.writer(file)

            writer.writerow([
                "transaction_id",
                "product_id",
                "supplier_id",
                "transaction_type",
                "quantity",
                "transaction_date"
            ])

            for transaction in transactions:

                writer.writerow([
                    transaction.id,
                    transaction.product_id,
                    transaction.supplier_id,
                    transaction.transaction_type,
                    transaction.quantity,
                    transaction.transaction_date
                ])

        print("\nTransactions exported successfully!")
        print("File Name:", filename)
        print("Total Transactions Exported:", len(transactions))

    except Exception as error:
        print("Transaction Export Error:", error)

    finally:
        db.close()

# ==========================================
# MAIN MENU
# ==========================================

def main_menu():

    while True:

        print("""
==========================================
      INVENTORY MANAGEMENT SYSTEM
==========================================
1. Supplier Management
2. Product Management
3. Stock Management
4. Low Stock Report
5. Daily Transaction Report
6. Export Products to CSV
7. Export Transactions to CSV
8. Exit
""")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            supplier_menu()

        elif choice == "2":
            product_menu()

        elif choice == "3":
            stock_menu()

        elif choice == "4":
            low_stock_report()

        elif choice == "5":
            daily_transaction_report()

        elif choice == "6":
            export_products_csv()

        elif choice == "7":
            export_transactions_csv()

        elif choice == "8":
            print("\nExiting Inventory Management System.")
            break

        else:
            print("Invalid choice. Please try again.")


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main_menu()

# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main_menu()
