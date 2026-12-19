---
source: ../product.md
source-hash: 484cd47a06dd
translated-with: deepseek:deepseek-chat
translated: 2026-12-19
---

> ترجمه‌ی ماشینی، برای خواندن راحت‌تر. مرجع، نسخه‌ی انگلیسی است: [product.md](../product.md)

# Product (Local Image Studio چیست)

## Summary

LIS · Local Image Studio با AI روی کامپیوتر خودتان تصویر می‌سازد و ویرایش می‌کند، از browser یا گوشی، بدون cloud، account یا subscription. روی Apple Silicon Macها و PCهای NVIDIA با Linux یا Windows اجرا می‌شود. یک تصویر یا تغییر را با کلمات ساده توصیف می‌کنید: ساخت از متن، ویرایش با کلمات، ویرایش فقط یک ناحیه، close-up، person swap و به‌صورت اختیاری photo to video. روی FLUX.2 Klein 9B، SAM 3 و ComfyUI ساخته شده. repo از 2026-11-03 عمومی است (Apache 2.0). Ali خودش از آن استفاده می‌کند؛ هنوز کاربر بیرونی ندارد (Ali، 2026-12-19). لیست کامل featureها و راهنماها در [README](../../../../README.md) است.

## User story

> به‌عنوان کسی که عکس‌ها را ویرایش می‌کند، می‌خواهم تغییر را با کلمات ساده توصیف کنم و
> آن را روی کامپیوتر خودم بگیرم، تا عکس‌هایم هرگز از home network من خارج نشوند. —
> `unknown` (از README)

## Decisions

- **PRD-1 · فقط local: عکس‌ها و promptها هرگز از home network خارج نمی‌شوند؛ بدون external service یا CDN.** — `unknown` (از README و docs/architecture.md)
- **PRD-2 · عمومی و open source تحت Apache 2.0؛ هر model licence خودش را دارد ([models-and-licenses.md](../../../models-and-licenses.md)).** — `unknown` 2026-11-03
- **PRD-3 · پلتفرم‌ها: Apple Silicon Macها (MLX) و GPUهای NVIDIA روی Linux یا Windows (Docker Desktop و WSL 2).** — `unknown` 2026-10-30 و 2026-11-05
- **PRD-4 · repo عمومی است؛ taskها در Linear (private) هستند.** — `user:ali` 2026-12-19 (intent اینجا تنظیم شد، با docs عمومی و taskهای private)

## Watch out

- همه‌چیز در این repo، از جمله همین صفحه‌ها، عمومی است: هیچ hostname، IP، token یا عکس شخصیِ private اینجا نباشد.

## History

- 2026-12-19 · تنظیم Intent v5 ([Set up intent v5 for Local Image Studio](https://linear.app/ali-abbasi/issue/PRJ-191)).
- 2026-11-05 · راه‌اندازی Windows با Docker Desktop و WSL 2.
- 2026-11-03 · آماده‌سازی برای release عمومی.

<!-- translation blocks: hashes of the English blocks above, so unchanged ones stay unchanged
afadeeb979
7f12c8c687
111fe592fc
56cff30eed
f8b0c18812
32490a85df
523a2b54f9
8fa670a9bb
1795c8261d
feb49b2b53
d602a47b3e
ba936d0d01
82084b6149
d1dcfd4761
5a2b6b2ef6
8ba9ea534c
-->
