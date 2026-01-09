from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from pydantic import BaseModel
from typing import Optional, List

engine = create_engine("sqlite:///users.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

app = FastAPI(title="Integration with SQL")

# database model
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    role = Column(String(100), nullable=False)

Base.metadata.create_all(engine)

#pydantic models(Dataclass)
class UserCreate(BaseModel):
    name: str
    email: str
    role: str

class UserReponse(BaseModel):
    id: int
    name: str
    email: str
    role: str

class config:
    from_attribute = True

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

get_db()

@app.get("/")
def root():
    return {"message": "intro to Fastapi SQLwewe"}

@app.get("/users/{user_id}", response_model=UserReponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id==user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="user not found")
    return user

@app.post("/users/", response_model=UserReponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email==user.email).first():
        raise HTTPException(status_code=404, detail="user already exist")
    
    # create a new uer
    new_user = User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

# update user
@app.put("/users/{user_id}", response_model=UserReponse)
def update_user(user_id: str, user:UserCreate, db: Session=Depends(get_db)):

    current_user = db.query(User).filter(User.id==user_id).first()
    if not current_user:
        return HTTPException(status_code=404, detail="user not found")
    
    for field, value in user.dict().items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)
    return current_user

# delete user
@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session=Depends(get_db)):
    current_user = db.query(User).filter(User.id==user_id).first()
    if not current_user:
        return HTTPException(status_code=404, detail="user not found")
    
    db.delete(current_user)
    db.commit()
    # db.refresh(current_user)
    return {"message": "user deleted!"}

@app.get("/users/", response_model=List[UserReponse])
def get_users(db: Session=Depends(get_db)):
    return db.query(User).all()


# def create_user():
#     pass