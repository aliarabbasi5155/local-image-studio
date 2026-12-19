---
source: ../install.md
source-hash: ecdf5fb07c88
translated-with: deepseek:deepseek-chat
translated: 2026-12-19
---

> ترجمه‌ی ماشینی، برای خواندن راحت‌تر. مرجع، نسخه‌ی انگلیسی است: [install.md](../install.md)

# نصب و phone

## Summary

## خلاصه یک installer برای هر platform: `install.sh` روی Mac یا Linux، `install.ps1` روی Windows (Docker Desktop با WSL 2)، یا `docker compose` روی Linux. launcherها با double-click اجرا می‌شوند. phone آن را مثل یک app از طریق Wi-Fi خانه با HTTPS نصب می‌کند و از یک certificate authority خانگی که روی کامپیوتر ساخته شده استفاده می‌کند. Android عکس‌ها را از gallery به آن share می‌کند، iPhone از طریق یک Shortcut، و library را می‌شود دور از خانه به‌صورت offline browse کرد. راهنماها: [Mac](../../../install-mac.md)، [Windows](../../../install-windows.md)، [Docker](../../../install-docker.md)، [Linux](../../../install-linux.md)، [phone](../../../phone.md).

## Decisions

- **INS-1 · فقط شبکه خانه: portهای 7878 و 7443 هرگز نباید به internet expose شوند؛ یک PIN تصادفی شش‌رقمی، sign-in با rate limit، و تغییرات cross-origin رد می‌شوند.** — `unknown` ([architecture.md](../../../architecture.md))
- **INS-2 · home CA با name constraint به نام‌های `.local`، `localhost` و private IP rangeها محدود است؛ key آن در `runtime/home-ca/` می‌ماند؛ بعد از راه‌اندازی HTTPS، HTTP معمولی به دستگاه‌های دیگر فقط صفحه setup را نشان می‌دهد، تا PIN هرگز بدون رمزنگاری از شبکه عبور نکند.** — `unknown`
- **INS-3 · محل اجرای هر چیز: launchd روی Mac، systemd user serviceها روی Linux، containerها با Docker؛ Docker روی Mac نمی‌تواند از Apple GPU استفاده کند، پس engine آنجا به‌صورت launchd service می‌ماند.** — `unknown`
- **INS-4 · app نصب‌شده روی phone دور از خانه هم با library کار می‌کند (offline browsing).** — `unknown` 2026-10-29

## History

- ## تاریخچه
- 2026-11-05 · راه‌اندازی Windows با Docker Desktop و WSL 2. <<<12>>> - 2026-10-30 · deploy Ubuntu CUDA با controlهای Docker Desktop؛ بررسی‌های نصب phone درست شد.

<!-- translation blocks: hashes of the English blocks above, so unchanged ones stay unchanged
65d958e39a
7f12c8c687
5819148563
32490a85df
8e3b5ed831
70b9341981
3544a26c3b
4192c000c0
82084b6149
5a2b6b2ef6
1344461144
-->
