from models import Supplier, Product
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func
from models import Product, Transaction
from models import Supplier, Product, Transaction
from schemas import SupplierCreate, SupplierUpdate
from schemas import (
    SupplierCreate,
    SupplierUpdate,
    ProductCreate,
    ProductUpdate
)
from logging_config import logger


class SupplierService:

    # CREATE SUPPLIER
    @staticmethod
    def create_supplier(
        db: Session,
        supplier_data: SupplierCreate
    ):

        new_supplier = Supplier(
            **supplier_data.model_dump()
        )

        try:
            db.add(new_supplier)
            db.commit()
            db.refresh(new_supplier)

            logger.info(
                f"Supplier created: {new_supplier.name}"
            )

            return new_supplier

        except IntegrityError:
            db.rollback()

            logger.warning(
                "Duplicate supplier email attempted"
            )

            raise ValueError(
                "Supplier email already exists"
            )

    # GET ALL SUPPLIERS
    @staticmethod
    def get_all_suppliers(db: Session):

        return (
            db.query(Supplier)
            .order_by(Supplier.id)
            .all()
        )

    # GET SINGLE SUPPLIER
    @staticmethod
    def get_supplier(
        db: Session,
        supplier_id: int
    ):

        supplier = db.query(Supplier).filter(
            Supplier.id == supplier_id
        ).first()

        if not supplier:
            raise ValueError("Supplier not found")

        return supplier

    # UPDATE SUPPLIER
    @staticmethod
    def update_supplier(
        db: Session,
        supplier_id: int,
        supplier_data: SupplierUpdate
    ):

        supplier = SupplierService.get_supplier(
            db,
            supplier_id
        )

        update_data = supplier_data.model_dump(
            exclude_unset=True
        )

        for key, value in update_data.items():
            setattr(supplier, key, value)

        try:
            db.commit()
            db.refresh(supplier)

            logger.info(
                f"Supplier updated: {supplier.name}"
            )

            return supplier

        except IntegrityError:
            db.rollback()

            raise ValueError(
                "Supplier email already exists"
            )

    # DELETE SUPPLIER
    @staticmethod
    def delete_supplier(
        db: Session,
        supplier_id: int
    ):

        supplier = SupplierService.get_supplier(
            db,
            supplier_id
        )

        # Prevent deleting a supplier who has products
        existing_product = db.query(Product).filter(
            Product.supplier_id == supplier_id
        ).first()

        if existing_product:
            raise ValueError(
                "Cannot delete supplier. "
                "Supplier has associated products."
            )

        db.delete(supplier)
        db.commit()

        logger.info(
            f"Supplier deleted: {supplier.name}"
        )

        return {
            "message": "Supplier deleted successfully"
        }


# =====================================
# PRODUCT SERVICE
# =====================================

class ProductService:

    # CREATE PRODUCT
    @staticmethod
    def create_product(db, product_data):

        supplier = db.query(Supplier).filter(
            Supplier.id == product_data.supplier_id
        ).first()

        if not supplier:
            raise ValueError("Supplier not found")

        new_product = Product(
            **product_data.model_dump()
        )

        try:
            db.add(new_product)
            db.commit()
            db.refresh(new_product)

            logger.info(
                f"Product created: {new_product.product_code}"
            )

            return new_product

        except IntegrityError:
            db.rollback()

            raise ValueError(
                "Product code already exists or database constraint failed"
            )

    # GET ALL PRODUCTS
    @staticmethod
    def get_all_products(db):

        return (
            db.query(Product)
            .order_by(Product.id)
            .all()
        )

    # GET SINGLE PRODUCT
    @staticmethod
    def get_product(db, product_id):

        product = db.query(Product).filter(
            Product.id == product_id
        ).first()

        if not product:
            raise ValueError("Product not found")

        return product

    # UPDATE PRODUCT
    @staticmethod
    def update_product(db, product_id, product_data):

        product = ProductService.get_product(
            db,
            product_id
        )

        update_data = product_data.model_dump(
            exclude_unset=True
        )

        if "supplier_id" in update_data:
            supplier = db.query(Supplier).filter(
                Supplier.id == update_data["supplier_id"]
            ).first()

            if not supplier:
                raise ValueError("Supplier not found")

        try:
            for key, value in update_data.items():
                setattr(product, key, value)

            db.commit()
            db.refresh(product)

            logger.info(
                f"Product updated: {product.product_code}"
            )

            return product

        except IntegrityError:
            db.rollback()

            raise ValueError(
                "Product code already exists or database constraint failed"
            )

    # DELETE PRODUCT
    @staticmethod
    def delete_product(db, product_id):

        product = ProductService.get_product(
            db,
            product_id
        )

        existing_transaction = db.query(Transaction).filter(
            Transaction.product_id == product_id
        ).first()

        if existing_transaction:
            raise ValueError(
                "Cannot delete product because transaction history exists"
            )

        product_code = product.product_code

        db.delete(product)
        db.commit()

        logger.info(
            f"Product deleted: {product_code}"
        )

        return {
            "message": "Product deleted successfully"
        }


    @staticmethod
    def search_products(db, name=None, category=None, min_price=None, max_price=None):
        query = db.query(Product)

        if name:
            query = query.filter(Product.name.ilike(f"%{name}%"))

        if category:
            query = query.filter(Product.category.ilike(f"%{category}%"))

        if min_price is not None:
            query = query.filter(Product.price >= min_price)

        if max_price is not None:
            query = query.filter(Product.price <= max_price)

        return query.order_by(Product.name.asc()).all()


    @staticmethod
    def search_products(db, name=None, category=None, min_price=None, max_price=None):
        query = db.query(Product)

        if name:
            query = query.filter(Product.name.ilike(f"%{name}%"))

        if category:
            query = query.filter(Product.category.ilike(f"%{category}%"))

        if min_price is not None:
            query = query.filter(Product.price >= min_price)

        if max_price is not None:
            query = query.filter(Product.price <= max_price)

        return query.order_by(Product.name.asc()).all()


# ==============================
# STOCK MANAGEMENT SERVICE
# ==============================

class StockService:

    @staticmethod
    def stock_in(db, product_id, quantity):

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")

        product = db.query(Product).filter(
            Product.id == product_id
        ).first()

        if not product:
            raise ValueError("Product not found")

        try:
            # Increase available stock
            product.quantity += quantity

            # Create stock IN transaction
            transaction = Transaction(
                product_id=product.id,
                supplier_id=product.supplier_id,
                transaction_type="IN",
                quantity=quantity
            )

            db.add(transaction)

            # Save both changes together
            db.commit()
            db.refresh(product)
            db.refresh(transaction)

            logger.info(
                f"Stock IN: {quantity} units of {product.name}"
            )

            return product, transaction

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def stock_out(db, product_id, quantity):

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")

        product = db.query(Product).filter(
            Product.id == product_id
        ).first()

        if not product:
            raise ValueError("Product not found")

        # Check available stock
        if product.quantity < quantity:
            raise ValueError(
                f"Insufficient stock. Available quantity: {product.quantity}"
            )

        try:
            # Decrease available stock
            product.quantity -= quantity

            # Create stock OUT transaction
            transaction = Transaction(
                product_id=product.id,
                supplier_id=None,
                transaction_type="OUT",
                quantity=quantity
            )

            db.add(transaction)

            # Save both changes together
            db.commit()
            db.refresh(product)
            db.refresh(transaction)

            logger.info(
                f"Stock OUT: {quantity} units of {product.name}"
            )

            return product, transaction

        except Exception:
            db.rollback()
            raise


# ==========================================
# REPORT SERVICE
# ==========================================

class ReportService:

    # LOW STOCK REPORT
    @staticmethod
    def get_low_stock_products(db):

        products = (
            db.query(Product)
            .filter(Product.quantity < 10)
            .order_by(Product.quantity.asc())
            .all()
        )

        return products

    # DAILY TRANSACTION REPORT
    @staticmethod
    def get_daily_transaction_report(db, report_date):

        transactions = (
            db.query(Transaction, Product.name)
            .join(
                Product,
                Transaction.product_id == Product.id
            )
            .filter(
                func.date(Transaction.transaction_date) == report_date
            )
            .order_by(Transaction.transaction_date.asc())
            .all()
        )

        total_stock_in = 0
        total_stock_out = 0

        for transaction, product_name in transactions:

            if transaction.transaction_type == "IN":
                total_stock_in += transaction.quantity

            elif transaction.transaction_type == "OUT":
                total_stock_out += transaction.quantity

        return {
            "transactions": transactions,
            "total_stock_in": total_stock_in,
            "total_stock_out": total_stock_out
        }
