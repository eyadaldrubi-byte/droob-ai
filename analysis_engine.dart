import '../models/analysis_result.dart';
import 'binance_service.dart';
class AnalysisEngine {
 static double sma(List<double> x,int n)=>x.sublist(x.length-n).reduce((a,b)=>a+b)/n;
 static double rsi(List<double> c){ double g=0,l=0; for(int i=c.length-14;i<c.length;i++){final d=c[i]-c[i-1]; if(d>=0)g+=d;else l-=d;} if(l==0)return 100; final rs=g/l; return 100-(100/(1+rs)); }
 static Future<AnalysisResult> analyze(String s,String tf) async {
  final d=await BinanceService.candles(s,tf); final c=d.map((e)=>e.close).toList(); final price=c.last;
  final a7=sma(c,7),a25=sma(c,25),a99=sma(c,99),rv=rsi(c);
  final support=d.sublist(d.length-30).map((e)=>e.low).reduce((a,b)=>a<b?a:b); final resistance=d.sublist(d.length-30).map((e)=>e.high).reduce((a,b)=>a>b?a:b);
  int score=50; if(a7>a25)score+=12;else score-=12; if(a25>a99)score+=18;else score-=18; if(rv>=50&&rv<72)score+=10; if(price>support)score+=5;
  score=score.clamp(0,100); final bullish=score>=60; final trend=bullish?'صاعد':'هابط / انتظار';
  final risk=(price-support).abs().clamp(price*.003, price*.08); final entryLow=price*0.995, entryHigh=price*1.003;
  final sl=bullish?price-risk*1.2:price+risk*1.2;
  final t1=bullish?price+risk*1.2:price-risk*1.2, t2=bullish?price+risk*2.2:price-risk*2.2, t3=bullish?price+risk*3.2:price-risk*3.2;
  final summary='الاتجاه $trend. ${price>resistance*.995?'السعر قريب من مقاومة قوية؛ انتظر التأكيد.':'راقب منطقة الدخول ووقف الخسارة ولا تطارد الحركة.'}';
  return AnalysisResult(symbol:s,interval:tf,trend:trend,summary:summary,price:price,entryLow:entryLow,entryHigh:entryHigh,stopLoss:sl,target1:t1,target2:t2,target3:t3,score:score.toDouble(),ma7:a7,ma25:a25,ma99:a99,rsi:rv,support:support,resistance:resistance);
 }
}
