1. ارفع الملفات الثلاثة (main.py + requirements.txt + Procfile) على Render أو أي استضافة تدعم Python.
2. في Render:
   - أنشئ خدمة Web Service جديدة.
   - اختر Python.
   - اربطها بمجلد فيه الملفات.
   - ضع الأمر: worker: python main.py
3. شغل البوت وسيعمل بـ polling (لا تحتاج Webhook).