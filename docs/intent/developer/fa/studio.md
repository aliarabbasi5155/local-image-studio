---
source: ../studio.md
source-hash: 7828c9995a9d
translated-with: deepseek:deepseek-chat
translated: 2026-12-19
---

> ترجمه‌ی ماشینی، برای خواندن راحت‌تر. مرجع، نسخه‌ی انگلیسی است: [studio.md](../studio.md)

# Studio (وب‌سایت)

## خلاصه

یک سرور کوچک aiohttp با frontend ساده‌ی HTML/JS، بدون سرویس خارجی. کتابخانه را در `studio-data/` نگه می‌دارد: SQLite برای پروژه‌ها، jobها و recipeها، به‌علاوه فایل‌های تصویر. هر request را به یک workflow در ComfyUI تبدیل می‌کند و نتیجه را post-process می‌کند: ترکیب کردن ویرایش‌های area با تصویر اصلی، colour matching، کامپوزیت close-up، thumbnail. viewer یک عکس تمام‌صفحه را همراه ابزارهایش در همان صفحه نشان می‌دهد. هر ویرایش به پروژه‌اش می‌پیوندد؛ نگه داشتن (press and hold) آن را با parent یا تصویر اصلی مقایسه می‌کند. مراحل در [راهنمای کاربر](../../../user-guide.md) هست.

## تصمیم‌ها

- **STU-1 · ویرایش‌ها ابعاد دقیق عکس را حفظ می‌کنند؛ تصویر اصلی هرگز تغییر نمی‌کند؛ بیرون از area نقاشی‌شده یا انتخاب‌شده با SAM هر پیکسل دست‌نخورده می‌ماند.** — `unknown` (از README)
- **STU-2 · هر تصویر یک recipe نگه می‌دارد (prompt، seed، settings، نسخه‌های model).** — `unknown`
- **STU-3 · آپلودها و نتیجه‌های جدید به‌صورت JPEG ذخیره می‌شوند، نه PNG.** — `unknown` 2026-10-29
- **STU-4 · پروژه‌ها clipهای خودشان را نگه می‌دارند؛ هر پروژه جدیدترین تصویرش را نشان می‌دهد؛ یک view برای لیست تصاویر وجود دارد.** — `unknown` 2026-10-29
- **STU-5 · مرورگر و گوشی با یک PIN به آن دسترسی دارند؛ HTTPS روی 7443، HTTP روی 7878.** — `unknown` ([architecture.md](../../../architecture.md))

## تاریخچه

- 2026-10-29 · چرخه‌ی close-up، replay و مقایسه‌ها تمام شد؛ viewer از نو طراحی شد.

<!-- translation blocks: hashes of the English blocks above, so unchanged ones stay unchanged
3ac4d3c968
7f12c8c687
9cde913259
32490a85df
3e68aad1c4
8276019bdb
88356a26f5
d6428deaac
11aecdf7af
82084b6149
3c41f637cf
-->
