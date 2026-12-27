<p align="center"><img src="docs/logo-full.png" width="260" alt="Glassy"></p>

<h1 align="center">Glassy</h1>
<p align="center"><b>Make Windows 11 look like glass: glass icons, a glass taskbar and living wallpapers. Free and open source.</b></p>

<p align="center">
  <a href="../../releases/latest"><img alt="Download" src="https://img.shields.io/github/v/release/mrcaeed/glassify?label=Download&style=for-the-badge&color=8A5CFF"></a>
  <img alt="Windows 11" src="https://img.shields.io/badge/Windows-11-2FC8FF?style=for-the-badge">
  <img alt="License" src="https://img.shields.io/github/license/mrcaeed/glassify?style=for-the-badge&color=FF5FBF">
</p>

<p align="center"><img src="docs/app.png" width="860" alt="The Glassy app"></p>

## What it does

- **Glass icons for everything.** Folders, This PC, the Recycle Bin, drives, file types and the icons of **your own apps** are redrawn as glass on your PC, in the colour you pick. There are six styles: Bubble, Liquid, Crystal, Neon, Lens and Fade.
- **A glass taskbar with 55+ designs.** These include a Mac-style dock whose icons grow under the mouse, crystal, liquid glass, neon, aurora, prism, galaxy and LED, plus curved and floating designs. You can choose round icons and smart hide. It keeps the real Windows features: right-click an app and you get its own jump list, and the clock, Wi-Fi, sound, language, touch keyboard and hidden-icons buttons all work.
- **Living wallpapers.** Glassy has 21 animated glass scenes of its own, plus live cameras from around the world sorted by country. It can also play hundreds of free-licence videos and 4K photos from Wikimedia Commons, in 23 categories, or any video or picture of your own. Moving wallpapers pause by themselves during games and full-screen video.
- **Stars & fandom.** Football players and clubs, anime, games and films open on the sites that publish them as live wallpapers. When you download one there, Glassy offers to set it at once.
- **Live preview.** The preview shows your own wallpaper and your choices before anything is changed.
- **Exact undo.** Every change is written to a journal first, so you can restore all of it or only some parts. Uninstalling restores everything. You can also back up your setup to a `.glassify` file.
- **10 languages.** English, فارسی, Türkçe, العربية, Azərbaycan, Español, Italiano, Português (Brasil), Deutsch and Français.
- **App designs.** The app itself comes in Prism, Aurora, Noir Gold, Liquid and Neon.

<p align="center"><img src="docs/docks.png" width="860" alt="Some of the taskbar designs"></p>

## Install

1. Download the latest **`Glassify-Setup-<version>.exe`** from [Releases](../../releases/latest).
2. Run it. Glassy needs Windows 11 (22H2 or newer).

The installer is not code-signed yet, so Windows SmartScreen may say *"Windows protected your PC"*. Click **More info**, then **Run anyway**.

Glassy updates itself: when a new version is ready, it asks you before it installs it. You can also check from the About page.

### Is the file genuine?

- **Source:** every line of Glassy is in this repository. Each release links to the exact code it was built from (the `v<version>` tag), and the installer is built and tested by GitHub Actions from that code.
- **SHA-256:** each release shows the SHA-256 of the installer and has it in a `.sha256` file. After downloading, run this in PowerShell in the same folder and compare:

  ```powershell
  (Get-FileHash .\Glassify-Setup-<version>.exe -Algorithm SHA256).Hash
  ```

  If the two don't match, don't run the file.

<div dir="rtl">

**چطور مطمئن بشم فایل سالمه؟** کد کامل برنامه همین‌جاست و هر نسخه به کد دقیقی که ازش ساخته شده لینک داره. کنار هر نسخه یه کد SHA-256 هست، مثل اثر انگشت فایل. بعد از دانلود دستور بالا رو تو PowerShell بزن. عددش باید با همون کد یکی باشه، وگرنه فایل رو اجرا نکن.

</div>

## Safe by design

- Glassy only changes icons and appearance settings. Each change is journaled before it is made, so it can always be undone.
- It never injects code into Explorer or other apps, and it does not install third-party system tools.
- Elevated writes never follow links or junctions, and its scripts live in `Program Files`.
- Online content (new taskbar designs, news) may only add CSS and plain text. Anything else is refused.

## Build from source

```powershell
pip install pillow pywebview pystray pyinstaller
./build.ps1 -Python python
```

`app.py` is the window (HTML UI in `ui/`), `dock.py` the taskbar, `wall.py` the moving wallpaper, `engine/` the icon renderer, and `scripts/` the system changes and their undo.

## Support

Glassy is free. If you like it, you can support development with crypto from the **Donate** button in the app.

## Licence

[MIT](LICENSE). Photos and videos from Wikimedia Commons keep their own free licences; the author and licence show in the app. Brand symbols come from [Simple Icons](https://simpleicons.org) (CC0).

---

<p align="center"><b>Glassy</b> · شیشه‌ای کردن ویندوز ۱۱ · آیکون‌ها، تسکبار و والپیپر زنده · رایگان و متن‌باز</p>
