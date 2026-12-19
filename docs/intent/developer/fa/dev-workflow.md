---
source: ../dev-workflow.md
source-hash: 145f54acbd03
translated-with: deepseek:deepseek-chat
translated: 2026-12-19
---

> ترجمه‌ی ماشینی، برای خواندن راحت‌تر. مرجع، نسخه‌ی انگلیسی است: [dev-workflow.md](../dev-workflow.md)

# Dev workflow

## خلاصه

`make test` تست‌های Python و Node را با engine های fake اجرا می‌کند (به GPU یا model نیازی نیست)؛ `make check` بررسی‌های syntax، dependency و whitespace را اجرا می‌کند. یک GitHub workflow، Windows launcher را چک می‌کند. Task ها: [پروژه Linear با نام Local Image Studio](https://linear.app/ali-abbasi/project/local-image-studio-1acbc9dfb43f)، از طریق `scripts/intent_tasks.py`. جزئیات: [development.md](../../../development.md).

## تصمیم‌ها

- **DEV-1 · Intent v5: task ها در Linear (team PRJ، پروژه Local Image Studio)، doc ها در `docs/intent/`، نسخه‌های فارسی در `fa/`.** — `user:ali` 2026-12-19؛ تنظیم‌شده توسط `ai:claude-code/claude-opus-5-5`
- **DEV-2 · کار از طریق یک branch و یک PR به `main` انجام می‌شود و با squash-merge ادغام می‌شود.** — `ai:claude-code/claude-opus-5-5` 2026-12-19 (پیش‌فرض intent)
- **DEV-3 · تست‌ها از engine های fake استفاده می‌کنند، پس بدون GPU یا model دانلودشده اجرا می‌شوند؛ چک‌های engine واقعی از `scripts/generate.py` استفاده می‌کنند.** — `unknown`
- **DEV-4 · اپ port های مستند خودش را نگه می‌دارد (7878، 7443، 7877، 8188) و از یک block در `~/Repos/LocalCaddy/ports.toml` استفاده نمی‌کند.** دلیل: این port ها بخشی از راهنماهای عمومی install هستند؛ تغییرشان setup کاربران را خراب می‌کند. — `ai:claude-code/claude-opus-5-5` 2026-12-19 · Default

## History

- 2026-12-19 · Intent v5 تنظیم شد ([تنظیم intent v5 برای Local Image Studio](https://linear.app/ali-abbasi/issue/PRJ-191)).

<!-- translation blocks: hashes of the English blocks above, so unchanged ones stay unchanged
29bd6c0e2e
7f12c8c687
2d9785499d
32490a85df
be4045c1f5
31d220d999
d46cb025ee
29f10eb68f
82084b6149
d1dcfd4761
-->
