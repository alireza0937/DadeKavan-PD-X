from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import base64
from database import get_db, Base, engine
from models import User, RTDS
from pathlib import Path



app = FastAPI()
Base.metadata.create_all(bind=engine)

@app.get("/api/users/get/profile/{userid}")
def get_user_profile(
    userid: int,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == userid).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "id": user.id,
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
    }
    
    
@app.get("/api/users/get/photo/{userid}")
def get_user_photo(
    userid: int,
    db: Session = Depends(get_db)
):
    BASE_DIR = Path(__file__).resolve().parent.parent
    user = db.query(User).filter(User.id == userid).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    image_path = BASE_DIR / "app" / "media" / str(user.photo)
    if  image_path.is_dir():
        raise HTTPException(
            status_code=404,
            detail="User photo not found"
        )
    with open(image_path, "rb") as img_file:
        encoded_string = base64.b64encode(img_file.read())
        return encoded_string
    
    
@app.get("/api/RTDS/get/current/{id}")
def get_market_data(
        id:str,
        db: Session = Depends(get_db)):
    data = db.query(RTDS).filter(RTDS.instrument_id == id) .order_by(RTDS.timestamp.desc()).first()
    if not data:
        raise HTTPException(
            status_code=404,
            detail="Instrument not found"
        ) 
        
    return data

    
@app.get("/api/RTDS/get/historical/{id}")
def get_historical_market_data(
    id:str,
    db: Session = Depends(get_db)):

    data = db.query(RTDS).filter(RTDS.instrument_id == id).all()
    
    if not data:
        raise HTTPException(
            status_code=404,
            detail="Instrument not found"
        ) 
        
    return data

