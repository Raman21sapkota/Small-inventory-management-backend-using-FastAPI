from fastapi import Depends, FastAPI
from models import Product
from database import SessionLocal, engine
import database_models
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware, 
    allow_origins=["https://localhost:3000"],
    allow_methods=["*"]

    )

database_models.Base.metadata.create_all(bind=engine)


@app.get("/")
def greet():
    return "welcome"


p1= Product(id=1,name="phone",description= "budget phone",price= 99, quantity=10)
p2= Product(id=2,name="laptop",description= "budget laptop",price= 999,quantity=6)
p3= Product(id=3,name="pen",description= "blue pen",price= 1.99, quantity=100)
p4= Product(id=4,name="table",description= "wooden table",price= 199.99,quantity=20)
 
products = [
   p1,p2,p3,p4
]

def get_db():
    db = SessionLocal()
    try:
       yield db
    finally:
        db.close()


def init_db():
    db = SessionLocal()

    count = db.query(database_models.Product).count()

    if count == 0:
         for product in products:
             db.add(database_models.Product(**product.model_dump()))
         db.commit()    

init_db()

@app.get("/products")
def get_all_products(db: Session = Depends(get_db)):
   db_products = db.query(database_models.Product).all()
   return  db_products
            
@app.get("/product/id/{id}")
def get_product_by_id(id :int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        return db_product
    
    return "product not found"




@app.get("/product/price/{price}")
def get_that(price: float):
    for product in products:
        if product.price == price:
            return product
        
    return "not_found"    

@app.post("/product")
def add_product(product:Product, db: Session = Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return product

@app.put("/product")
def update_product(id : int, product :Product, db: Session = Depends(get_db) ):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db_product.name = product.name
        db_product.description = product.description
        db_product.price = product.price
        db_product.quantity = product.quantity
        db.commit()
        return "product updated"

    else:
        return "not product found"    
    

@app.delete("/delete/{id}")
def delete_product(id: int,db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return "product deleted"
    
    else:
        return "product not found"

      



