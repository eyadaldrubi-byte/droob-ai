import os
from typing import Literal
import httpx
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app=FastAPI(title='DROOB AI API',version='1.0.0')
app.add_middleware(CORSMiddleware,allow_origins=['*'],allow_credentials=False,allow_methods=['*'],allow_headers=['*'])
BINANCE='https://api.binance.com/api/v3/klines'

def sma(x,n): return float(np.mean(x[-n:]))
def ema(x,n):
    a=2/(n+1); v=float(x[0]); out=[]
    for z in x: v=a*z+(1-a)*v; out.append(v)
    return np.array(out)
def calc_rsi(c,n=14):
    d=np.diff(c); gains=np.maximum(d,0); losses=np.maximum(-d,0)
    ag=np.mean(gains[-n:]); al=np.mean(losses[-n:])
    if al==0: return 100.0
    rs=ag/al; return float(100-100/(1+rs))
def calc_atr(h,l,c,n=14):
    prev=np.r_[c[0],c[:-1]]; tr=np.maximum(h-l,np.maximum(np.abs(h-prev),np.abs(l-prev)))
    return float(np.mean(tr[-n:]))

def analysis(symbol,interval,rows):
    c=np.array([float(r[4]) for r in rows]); h=np.array([float(r[2]) for r in rows]); l=np.array([float(r[3]) for r in rows]); v=np.array([float(r[5]) for r in rows])
    price=float(c[-1]); ma7,ma25,ma99=sma(c,7),sma(c,25),sma(c,99); rsi=calc_rsi(c)
    macd_line=ema(c,12)-ema(c,26); signal=ema(macd_line,9); hist=float(macd_line[-1]-signal[-1])
    atr=calc_atr(h,l,c); support=float(np.min(l[-30:])); resistance=float(np.max(h[-30:])); avg_vol=float(np.mean(v[-20:])); vol_ratio=float(v[-1]/avg_vol) if avg_vol else 1
    score=50
    score += 15 if ma7>ma25 else -10
    score += 20 if ma25>ma99 else -20
    score += 10 if 50<=rsi<=70 else (-8 if rsi>75 else 0)
    score += 10 if hist>0 else -5
    score += 5 if vol_ratio>1.2 else 0
    score=max(0,min(100,score))
    trend='صاعد' if score>=65 else ('هابط' if score<=35 else 'جانبي / انتظار')
    bullish=score>=55
    entry_low=price-0.25*atr; entry_high=price+0.15*atr
    if bullish:
        sl=min(entry_low-1.2*atr, support-0.15*atr); risk=max(entry_high-sl,0.5*atr)
        t1=entry_high+1*risk; t2=entry_high+2*risk; t3=entry_high+3*risk
    else:
        sl=max(entry_high+1.2*atr, resistance+0.15*atr); risk=max(sl-entry_low,0.5*atr)
        t1=entry_low-1*risk; t2=entry_low-2*risk; t3=entry_low-3*risk
    rr=abs(t2-entry_high)/max(abs(entry_high-sl),1e-12)
    return {'symbol':symbol,'interval':interval,'price':price,'trend':trend,'score':score,'ma7':ma7,'ma25':ma25,'ma99':ma99,'rsi':rsi,'macd_histogram':hist,'atr':atr,'support':support,'resistance':resistance,'volume_ratio':vol_ratio,'entry_low':entry_low,'entry_high':entry_high,'stop_loss':sl,'target1':t1,'target2':t2,'target3':t3,'risk_reward':rr,'disclaimer':'تحليل آلي تعليمي وليس توصية مالية أو ضماناً للربح.'}

@app.get('/health')
def health(): return {'status':'ok','service':'DROOB AI API','version':'1.0.0'}

@app.get('/analyze/{symbol}')
async def analyze(symbol:str, interval:Literal['1m','3m','5m','15m','30m','1h','2h','4h','1d']='15m'):
    async with httpx.AsyncClient(timeout=15) as client:
        r=await client.get(BINANCE,params={'symbol':symbol.upper(),'interval':interval,'limit':200})
    if r.status_code!=200: raise HTTPException(400,'Market data unavailable or symbol invalid')
    return analysis(symbol.upper(),interval,r.json())

@app.get('/analyze-multi/{symbol}')
async def analyze_multi(symbol:str):
    out={}
    async with httpx.AsyncClient(timeout=20) as client:
        for interval in ['5m','15m','1h','4h']:
            r=await client.get(BINANCE,params={'symbol':symbol.upper(),'interval':interval,'limit':200})
            if r.status_code==200: out[interval]=analysis(symbol.upper(),interval,r.json())
    if not out: raise HTTPException(400,'No market data available')
    bullish=sum(1 for x in out.values() if x['trend']=='صاعد')
    return {'symbol':symbol.upper(),'frames':out,'consensus':'صاعد' if bullish>=3 else ('مختلط' if bullish>=1 else 'حذر / هابط')}

@app.post('/vision/analyze')
async def vision(image:UploadFile=File(...)):
    if not image.content_type or not image.content_type.startswith('image/'): raise HTTPException(400,'Image required')
    data=await image.read()
    if len(data)>10_000_000: raise HTTPException(413,'Image too large')
    # Adapter endpoint: keep provider credentials on the server only.
    return {'status':'ready_for_ai_provider','message':'تم استلام الصورة. اربط مزود رؤية AI من إعدادات الخادم لتفعيل تفسير الشارت.'}
