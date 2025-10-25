from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import Product
from schemas import ProductSchema

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Enable CORS for frontend
origins = ["http://localhost:5173"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- INITIAL DATA ----------
sample_products = [
    {"id": 1, "name": "pencil", "price": 3.0, "description": "write and exist temporarily"},
    {"id": 2, "name": "pen", "price": 10.0, "description": "write and exist permanently"}
]

def init_db():
    db = SessionLocal()
    if db.query(Product).count() == 0:
        for p in sample_products:
            db.add(Product(**p))
        db.commit()
    db.close()

init_db()

# ---------- ROUTES ----------
@app.get("/")
def welcome():
    return {"message": "Hello, I am Bala"}

@app.get("/products", response_model=list[ProductSchema])
def get_products():
    db = SessionLocal()
    products = db.query(Product).all()
    db.close()
    return products

@app.get("/products/{id}", response_model=ProductSchema)
def get_product(id: int):
    db = SessionLocal()
    product = db.query(Product).filter(Product.id == id).first()
    db.close()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.post("/products", response_model=ProductSchema)
def add_product(product: ProductSchema):
    db = SessionLocal()
    existing = db.query(Product).filter(Product.id == product.id).first()
    if existing:
        db.close()
        raise HTTPException(status_code=400, detail="Product with this ID already exists")
    new_product = Product(**product.dict())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    db.close()
    return new_product

@app.put("/products/{id}", response_model=ProductSchema)
def update_product(id: int, product: ProductSchema):
    db = SessionLocal()
    db_product = db.query(Product).filter(Product.id == id).first()
    if not db_product:
        db.close()
        raise HTTPException(status_code=404, detail="Product not found")
    db_product.name = product.name
    db_product.price = product.price
    db_product.description = product.description
    db.commit()
    db.refresh(db_product)
    db.close()
    return db_product

@app.delete("/products/{id}")
def delete_product(id: int):
    db = SessionLocal()
    db_product = db.query(Product).filter(Product.id == id).first()
    if not db_product:
        db.close()
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(db_product)
    db.commit()
    db.close()
    return {"message": "Product deleted successfully"}
