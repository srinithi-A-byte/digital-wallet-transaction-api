from decimal import Decimal
from uuid import uuid4
from flask import Blueprint,request,jsonify
from . import db
from .models import Wallet,Transaction
api=Blueprint('api',__name__,url_prefix='/api/v1')

def money(v):
 try:
  x=Decimal(str(v)); return x if x>0 and x.as_tuple().exponent>=-2 else None
 except: return None

@api.post('/wallets')
def create_wallet():
 d=request.get_json() or {};email=d.get('owner_email');currency=d.get('currency','INR')
 if not email:return jsonify(error='owner_email required'),400
 if Wallet.query.filter_by(owner_email=email).first():return jsonify(error='wallet exists'),409
 w=Wallet(owner_email=email,currency=currency);db.session.add(w);db.session.commit();return jsonify(serialize_wallet(w)),201

@api.get('/wallets/<int:wid>')
def get_wallet(wid):
 w=db.session.get(Wallet,wid);return (jsonify(serialize_wallet(w)) if w else (jsonify(error='not found'),404))

@api.post('/wallets/<int:wid>/deposit')
def deposit(wid):
 w=db.session.get(Wallet,wid);a=money((request.get_json() or {}).get('amount'))
 if not w:return jsonify(error='not found'),404
 if not a:return jsonify(error='invalid amount'),400
 w.balance+=a;w.version+=1;t=Transaction(reference=str(uuid4()),wallet_id=w.id,kind='DEPOSIT',amount=a,balance_after=w.balance);db.session.add(t);db.session.commit();return jsonify(serialize_tx(t)),201

@api.post('/wallets/<int:wid>/withdraw')
def withdraw(wid):
 w=db.session.get(Wallet,wid);a=money((request.get_json() or {}).get('amount'))
 if not w:return jsonify(error='not found'),404
 if not a:return jsonify(error='invalid amount'),400
 if w.balance<a:return jsonify(error='insufficient funds'),409
 w.balance-=a;w.version+=1;t=Transaction(reference=str(uuid4()),wallet_id=w.id,kind='WITHDRAW',amount=a,balance_after=w.balance);db.session.add(t);db.session.commit();return jsonify(serialize_tx(t)),201

@api.post('/transfers')
def transfer():
 d=request.get_json() or {};src=db.session.get(Wallet,d.get('from_wallet_id'));dst=db.session.get(Wallet,d.get('to_wallet_id'));a=money(d.get('amount'));key=request.headers.get('Idempotency-Key')
 if not key or not src or not dst or src.id==dst.id or not a:return jsonify(error='invalid transfer request'),400
 old=Transaction.query.filter_by(reference=key).first()
 if old:return jsonify(serialize_tx(old)),200
 if src.currency!=dst.currency:return jsonify(error='currency mismatch'),409
 if src.balance<a:return jsonify(error='insufficient funds'),409
 src.balance-=a;dst.balance+=a;src.version+=1;dst.version+=1
 out=Transaction(reference=key,wallet_id=src.id,kind='TRANSFER_OUT',amount=a,balance_after=src.balance,counterparty_wallet_id=dst.id);inn=Transaction(reference=str(uuid4()),wallet_id=dst.id,kind='TRANSFER_IN',amount=a,balance_after=dst.balance,counterparty_wallet_id=src.id)
 db.session.add_all([out,inn]);db.session.commit();return jsonify(transfer_reference=key,from_transaction=serialize_tx(out),to_transaction=serialize_tx(inn)),201

@api.get('/wallets/<int:wid>/transactions')
def transactions(wid):
 if not db.session.get(Wallet,wid):return jsonify(error='not found'),404
 rows=Transaction.query.filter_by(wallet_id=wid).order_by(Transaction.id.desc()).limit(100).all();return jsonify(items=[serialize_tx(t) for t in rows])

def serialize_wallet(w):return {'id':w.id,'owner_email':w.owner_email,'balance':float(w.balance),'currency':w.currency,'status':w.status,'version':w.version}
def serialize_tx(t):return {'id':t.id,'reference':t.reference,'wallet_id':t.wallet_id,'kind':t.kind,'amount':float(t.amount),'balance_after':float(t.balance_after),'counterparty_wallet_id':t.counterparty_wallet_id,'status':t.status,'created_at':t.created_at.isoformat()}
