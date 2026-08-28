from datetime import datetime
from . import db

class Wallet(db.Model):
    id=db.Column(db.Integer,primary_key=True); owner_email=db.Column(db.String(150),unique=True,nullable=False); balance=db.Column(db.Numeric(14,2),default=0,nullable=False); currency=db.Column(db.String(3),default='INR',nullable=False); status=db.Column(db.String(20),default='ACTIVE',nullable=False); version=db.Column(db.Integer,default=1,nullable=False); created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False)

class Transaction(db.Model):
    id=db.Column(db.Integer,primary_key=True); reference=db.Column(db.String(100),unique=True,nullable=False); wallet_id=db.Column(db.Integer,db.ForeignKey('wallet.id'),nullable=False); kind=db.Column(db.String(30),nullable=False); amount=db.Column(db.Numeric(14,2),nullable=False); balance_after=db.Column(db.Numeric(14,2),nullable=False); counterparty_wallet_id=db.Column(db.Integer); status=db.Column(db.String(20),default='COMPLETED',nullable=False); created_at=db.Column(db.DateTime,default=datetime.utcnow,nullable=False)
