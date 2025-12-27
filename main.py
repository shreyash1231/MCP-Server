from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import SessionLocal
import models, schemas

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/account")
def create_account(data: schemas.AccountCreate, db: Session = Depends(get_db)):
    acc = models.Account(name=data.name, email=data.email)
    db.add(acc)
    db.commit()
    db.refresh(acc)
    return acc


@app.post("/deposit/{account_id}")
def deposit(account_id: str, data: schemas.AmountRequest, db: Session = Depends(get_db)):
    try:
        account = (
            db.execute(
                select(models.Account)
                .where(models.Account.id == account_id)
                .with_for_update()
            )
            .scalars()
            .first()
        )

        if not account:
            raise HTTPException(404, "Account not found")

        account.balance += data.amount
        db.add(models.Transaction(account_id=account_id, type="deposit", amount=data.amount))
        db.commit()

        return {"balance": account.balance}

    except:
        db.rollback()
        raise

@app.post("/withdraw/{account_id}")
def withdraw(account_id: str, data: schemas.AmountRequest, db: Session = Depends(get_db)):
    try:
        account = (
            db.execute(
                select(models.Account)
                .where(models.Account.id == account_id)
                .with_for_update()
            )
            .scalars()
            .first()
        )

        if not account:
            raise HTTPException(404, "Account not found")

        if account.balance < data.amount:
            raise HTTPException(400, "Insufficient funds")

        account.balance -= data.amount
        db.add(models.Transaction(account_id=account_id, type="withdrawal", amount=data.amount))
        db.commit()

        return {"balance": account.balance}

    except:
        db.rollback()
        raise


@app.get("/transactions/{account_id}")
def transactions(account_id: str, db: Session = Depends(get_db)):
    return db.query(models.Transaction).filter_by(account_id=account_id).all()

@app.get("/balance/{account_id}")
def balance(account_id: str, db: Session = Depends(get_db)):
    acc = db.query(models.Account).filter_by(id=account_id).first()
    if not acc:
        raise HTTPException(404, "Account not found")
    return {"balance": acc.balance}
