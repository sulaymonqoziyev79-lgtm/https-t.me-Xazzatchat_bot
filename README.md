# XAZZATCHAT AI

Telegram guruhlari uchun Python asosidagi AI suhbat boti. Railway/Docker va keyinchalik VPS'ga ko'chirishga mos.

## Muhim xavfsizlik
- Telegram bot tokeni oldingi chatda oshkor bo'lgan bo'lsa, BotFather orqali darhol revoke qiling.
- Yangi tokenni faqat hostingning Variables/Secrets bo'limiga `BOT_TOKEN` nomi bilan kiriting.
- Tokenni menga, chatga yoki GitHub repository'ga yubormang.
- `AI_API_KEY` ham maxfiy hisoblanadi.
- Guruh a'zolariga botning ishlashi va xabarlar qayta ishlanishi haqida xabar bering.

## Ishga tushirish
1. Loyihani GitHub repository'ga yuklang. `.env` faylini yuklamang.
2. Railway'da New Project → Deploy from GitHub Repo tanlang.
3. Variables bo'limiga `BOT_TOKEN` qo'shing.
4. AI ulash uchun provayderingiz bergan `AI_API_KEY` ni kiriting. OpenAI-compatible API bo'lishi kerak.
5. `AI_BASE_URL` va `AI_MODEL` ni provayderingiz talabiga moslang.
6. Deploy qiling va Deploy Logs'da `Xazzatchat AI ishga tushmoqda` yozuvini tekshiring.

## Telegram sozlamasi
- BotFather'da `/setprivacy` → bot → Disable. Bu guruh xabarlarini ko'rish uchun kerak bo'lishi mumkin.
- Botni guruhga qo'shing. Faqat botga @mention yoki uning xabariga Reply qilinganda javob beradi.
- Botni administrator qilish shart emas, oddiy xabarlarni ko'rish uchun privacy sozlamasini tekshiring.

## Buyruqlar
- `/start`, `/help`, `/privacy`, `/forget`
- `/status` faqat `ADMIN_IDS` ichidagi raqamli Telegram user ID uchun.

## Bepul va 24/7 haqida
Kod bepul, lekin AI API va doimiy hosting bepul bo'lishi kafolatlanmaydi. Bepul hosting uyquga ketishi, resurs yoki foydalanish limitiga ega bo'lishi mumkin. Ishonchli 24/7 uchun keyinchalik doimiy VPS va doimiy disk kerak bo'ladi.

## Hozirgi versiya chegaralari
- Xotira bitta SQLite faylida; Railway'da persistent volume ulanmasa deploy paytida yo'qolishi mumkin.
- Bot faqat unga murojaat qilingan matnli xabarlarni saqlaydi.
- `/forget` shu guruhda foydalanuvchiga bog'langan yozuvlarni o'chiradi; boshqa zaxira nusxalar bo'lsa, ular alohida boshqariladi.
- Bu ishlab chiqish uchun mustahkam boshlang'ich loyiha, lekin production uchun guruhda sinov, persistent volume, monitoring, backup, rate limit va ma'lumotlarni saqlash siyosatini yakunlash kerak.
