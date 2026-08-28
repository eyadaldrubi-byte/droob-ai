# DROOB AI v1.0

مساعد تحليل فني للعملات الرقمية: بيانات Binance + مؤشرات MA/RSI/MACD/ATR + دعم ومقاومة + خطة دخول/وقف/أهداف.

## تشغيل Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS:
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
أو:
```bash
docker compose up --build
```
ثم افتح `http://localhost:8000/docs`.

## تشغيل تطبيق Flutter
```bash
cd mobile
flutter pub get
flutter run
```

> للأندرويد عند تشغيل Backend على نفس الكمبيوتر استخدم عنوان الشبكة المحلي للجهاز أو `10.0.2.2` للمحاكي، ولا تضع مفاتيح مزودي الذكاء الاصطناعي داخل APK.

## تنبيه
النتائج آلية وتعليمية وليست توصية مالية أو ضماناً للربح. اختبر النظام بحساب تجريبي وأدر المخاطر.
