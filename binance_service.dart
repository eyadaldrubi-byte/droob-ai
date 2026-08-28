import 'dart:convert';
import 'package:http/http.dart' as http;
class Candle { final double open,high,low,close,volume; Candle(this.open,this.high,this.low,this.close,this.volume); }
class BinanceService {
 static Future<List<Candle>> candles(String symbol,String interval) async {
   final u=Uri.parse('https://api.binance.com/api/v3/klines?symbol=$symbol&interval=$interval&limit=150');
   final r=await http.get(u).timeout(const Duration(seconds:12));
   if(r.statusCode!=200) throw Exception('تعذر جلب بيانات السوق');
   final x=jsonDecode(r.body) as List;
   return x.map((e)=>Candle(double.parse(e[1]),double.parse(e[2]),double.parse(e[3]),double.parse(e[4]),double.parse(e[5]))).toList();
 }
}
