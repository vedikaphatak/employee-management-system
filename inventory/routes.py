
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Product
from schemas import (
    SupplierCreate,
    SupplierUpdate,
    SupplierResponse,
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    StockMovementRequest,
)
from inventory.services import (
    SupplierService,
    ProductService,
    StockService,
    ReportService,
)


router = APIRouter(tags=["Inventory Management"])


# =====================================
# SUPPLIER APIs
# =====================================

@router.post("/suppliers", response_model=SupplierResponse, status_code=201)
def create_supplier(
    supplier_data: SupplierCreate,
    db: Session = Depends(get_db)
):
    try:
        return SupplierService.create_supplier(db, supplier_data)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.get("/suppliers", response_model=list[SupplierResponse])
def get_all_suppliers(db: Session = Depends(get_db)):
    return SupplierService.get_all_suppliers(db)


@router.get("/suppliers/{supplier_id}", response_model=SupplierResponse)
def get_supplier(supplier_id: int, db: Session = Depends(get_db)):
    try:
        return SupplierService.get_supplier(db, supplier_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.put("/suppliers/{supplier_id}", response_model=SupplierResponse)
def update_supplier(
    supplier_id: int,
    supplier_data: SupplierUpdate,
    db: Session = Depends(get_db)
):
    try:
        return SupplierService.update_supplier(
            db, supplier_id, supplier_data
        )
    except ValueError as error:
        status = 404 if str(error) == "Supplier not found" else 409
        raise HTTPException(status_code=status, detail=str(error))


@router.delete("/suppliers/{supplier_id}")
def delete_supplier(supplier_id: int, db: Session = Depends(get_db)):
    try:
        return SupplierService.delete_supplier(db, supplier_id)
    except ValueError as error:
        status = 404 if str(error) == "Supplier not found" else 409
        raise HTTPException(status_code=status, detail=str(error))


# =====================================
# PRODUCT APIs
# =====================================

@router.post("/products", response_model=ProductResponse, status_code=201)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db)
):
    try:
        return ProductService.create_product(db, product_data)
    except ValueError as error:
        status = 404 if str(error) == "Supplier not found" else 409
        raise HTTPException(status_code=status, detail=str(error))


@router.get("/products", response_model=list[ProductResponse])
def get_all_products(db: Session = Depends(get_db)):
    return ProductService.get_all_products(db)


@router.get("/products/search", response_model=list[ProductResponse])
def search_products(
    name: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    db: Session = Depends(get_db)
):
    return ProductService.search_products(
        db, name, category, min_price, max_price
    )


@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    try:
        return ProductService.get_product(db, product_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.put("/products/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db)
):
    try:
        return ProductService.update_product(
            db, product_id, product_data
        )
    except ValueError as error:
        status = 404 if str(error) in (
            "Product not found", "Supplier not found"
        ) else 409
        raise HTTPException(status_code=status, detail=str(error))


@router.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    try:
        return ProductService.delete_product(db, product_id)
    except ValueError as error:
        status = 404 if str(error) == "Product not found" else 409
        raise HTTPException(status_code=status, detail=str(error))


# =====================================
# STOCK APIs
# =====================================

@router.post("/stock/in")
def stock_in(
    stock_data: StockMovementRequest,
    db: Session = Depends(get_db)
):
    try:
        product, transaction = StockService.stock_in(
            db,
            stock_data.product_id,
            stock_data.quantity
        )

        return {
            "message": "Stock IN successful",
            "product_id": product.id,
            "product_name": product.name,
            "available_quantity": product.quantity,
            "transaction_id": transaction.id,
            "transaction_type": transaction.transaction_type,
            "transaction_quantity": transaction.quantity
        }

    except ValueError as error:
        status = 404 if str(error) == "Product not found" else 400
        raise HTTPException(status_code=status, detail=str(error))


@router.post("/stock/out")
def stock_out(
    stock_data: StockMovementRequest,
    db: Session = Depends(get_db)
):
    try:
        product, transaction = StockService.stock_out(
            db,
            stock_data.product_id,
            stock_data.quantity
        )

        return {
            "message": "Stock OUT successful",
            "product_id": product.id,
            "product_name": product.name,
            "available_quantity": product.quantity,
            "transaction_id": transaction.id,
            "transaction_type": transaction.transaction_type,
            "transaction_quantity": transaction.quantity
        }

    except ValueError as error:
        status = 404 if str(error) == "Product not found" else 400
        raise HTTPException(status_code=status, detail=str(error))


# =====================================
# REPORT APIs
# =====================================

@router.get("/reports/low-stock", response_model=list[ProductResponse])
def low_stock_report(db: Session = Depends(get_db)):
    return ReportService.get_low_stock_products(db)


@router.get("/reports/transactions")
def daily_transaction_report(
    report_date: date,
    db: Session = Depends(get_db)
):
    report = ReportService.get_daily_transaction_report(
        db, report_date
    )

    transactions = []

    for transaction, product_name in report["transactions"]:
        transactions.append({
            "transaction_id": transaction.id,
            "product_id": transaction.product_id,
            "product_name": product_name,
            "transaction_type": transaction.transaction_type,
            "quantity": transaction.quantity,
            "transaction_date": transaction.transaction_date
        })

    return {
        "report_date": report_date,
        "transactions": transactions,
        "total_stock_in": report["total_stock_in"],
        "total_stock_out": report["total_stock_out"],
        "net_stock_movement": (
            report["total_stock_in"] - report["total_stock_out"]
        )
    }
