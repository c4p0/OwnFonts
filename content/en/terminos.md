---
title: "Terms and conditions"
description: "Terms of use, privacy and licensing of OwnFonts."
layout: "legal"
updated: "December 23, 2026"
---

OwnFonts (https://ownfonts.org) is a free and experimental service, 100% free software ([AGPLv3](#licencia)), for creating fonts from your handwriting. By using it you accept these terms. If you do not agree, do not use it.

## 1. Owner and contact {#contacto}

OwnFonts is maintained by **c4p0** (https://github.com/c4p0). For any question or request about your data, open an issue in the [OwnFonts repository](https://github.com/c4p0/OwnFonts/issues).

GitHub issues are **public**: do not write your email or other personal data in them. Give your display name on OwnFonts and we will explain how to continue privately.

## 2. The service

- You download a template, fill it in by hand and upload it; OwnFonts generates your font in TTF, OTF and WOFF2.
- The editor lets you adjust spacing, kerning, ligatures and joined script. It is **experimental**: it may change, fail or disappear.
- The service is provided **"as is"**, with no guarantee of availability or results. Keep a copy of your fonts: we are not a storage service.
- The [user guide](../manual/) explains step by step how to create, adjust and install your font.

## 3. Acceptable use

By uploading content (templates, images or fonts) you declare that you have the right to do so. You may not:

- upload third-party fonts or drawings without permission, or use the service to infringe copyright or trademarks;
- upload illegal or offensive content, or anything that is not a template or a font;
- try to overload, attack or get around the limits of the service.

We may remove content and close accounts that break these rules.

## 4. Your fonts {#tus-fuentes}

- **The fonts you create are yours.** OwnFonts claims no rights over your handwriting or the generated fonts.
- **Unshared** fonts stay stored on the server and do not expire. They are not listed anywhere, but anyone who knows the file name could download them. To have one deleted, ask in the [OwnFonts repository](https://github.com/c4p0/OwnFonts/issues) giving its name.
- With an account you can **save a font to your account** (up to 20): it is private, only you can see and download it, and it doesn't expire. It is deleted when you remove it or if your account is deleted.
- Fonts you upload to the editor from your computer are only used to adjust them and are deleted after **24 hours**; they are never published.
- Every generated font carries an **origin mark** in its metadata: “Created with OwnFonts”, the link to the source code and the address of the site that generated it. It contains no data about you. Since the font is yours, you can change that metadata with any font editor.

## 5. Fonts shared with the community {#compartidas}

You can share a font with your account or without signing in. When you share it:

- You choose its free license: the **[SIL Open Font License 1.1](https://openfontlicense.org)** (default), which allows anyone to use, modify and redistribute it, including for commercial purposes, but not to sell it on its own, and requires modified versions to be renamed; **[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.en)**, which dedicates it to the public domain with no conditions; or **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.en)**, which allows any use as long as you are credited as the author. You are credited with your **display name**, not your email. The license is recorded in the font files. Fonts shared before December 15, 2026 keep the CC BY 4.0 license.
- It appears in the font tester and in the community list, and it can be downloaded. It does not expire.
- You can **remove it** at any time from the community list. It will no longer be on OwnFonts, but its license **cannot be revoked** for anyone who has already obtained it.
- **Without signing in**, the font is published as “Unknown” and isn’t linked to any account, so **you won’t be able to remove it yourself**: to take it down, ask in the [OwnFonts repository](https://github.com/c4p0/OwnFonts/issues) giving its name. There is a daily limit on publications without signing in per connection.
- Only share fonts made with your own handwriting.

## 6. Free fonts in the tester

The sample fonts in the tester belong to their authors and are **free**: they are distributed under the SIL Open Font License 1.1 or the Apache 2.0 license. Each one shows its author, its license and its original page, and you can download the license text.

## 7. Accounts

- You can create an account with an email and password or sign in with Google.
- You are responsible for keeping your password safe.
- To delete your account, ask in the [OwnFonts repository](https://github.com/c4p0/OwnFonts/issues). Once it is deleted, your shared fonts may remain published under their license unless you remove them first.
- To create an account you must be old enough under the law of your country to accept these terms yourself or, if you are not, have the permission of your parents or guardians.

## 8. Privacy {#privacidad}

We only process the data needed for the service to work:

| Data | Purpose | How long |
|---|---|---|
| Email and display name | Identify your account; the name appears next to your shared fonts | While you have an account |
| Password | Sign in. Only an encrypted hash (scrypt) is stored, never the password | While you have an account |
| Google identifier | Sign in with Google (we only receive your email and your name) | While you have an account |
| Template images and PDFs | Generate the font | Deleted when finished |
| IP address | Limit login attempts and abuse; technical web server logs | A few minutes in memory; 14 days in the logs |

- **Usage statistics:** we count page views, template downloads and generated fonts to improve the service. We use no cookies for this and do not store your IP: it is used on the spot to infer country and city (local DB-IP database) and an anonymous identifier that changes every day. Details are deleted after 90 days; only totals remain. [IP Geolocation by DB-IP](https://db-ip.com) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
- **Cookies:** a technical session cookie (`ownfonts_session`, 30 days) if you sign in, and a preference cookie with the site language (`of_lang`, 1 year). We do not use advertising or analytics cookies.
- **Third parties:** the optional sign-in uses **Google**, and in that case [Google's privacy policy](https://policies.google.com/privacy) applies. The upload form is protected against abuse by our own free-software check (**ALTCHA**, plus a hidden trap field) that runs in your browser and sends no data to third parties. The site loads typefaces from Google Fonts.
- We do not sell or share your data.
- You can request access to, correction or deletion of your data in the [OwnFonts repository](https://github.com/c4p0/OwnFonts/issues).
- **Legal basis:** we process your account data and your files to provide the service you ask for, and the IP address and statistics on the basis of our legitimate interest in protecting and improving the service.
- If you think we are not handling your data properly, you can complain to the data protection authority of your country.

## 9. Source code and license {#licencia}

The OwnFonts code is free software under the **[GNU Affero General Public License v3.0](https://www.gnu.org/licenses/agpl-3.0.html)** or any later version. The site theme (Kross, by Themefisher) is MIT-licensed.

**Third-party software.** OwnFonts relies on these free software projects, each under its own license. On the server: Hugo (Apache 2.0), Node.js (MIT), Express (MIT), Python (PSF), FontForge (GPL), Potrace (GPL), ImageMagick (ImageMagick License), OpenCV (Apache 2.0), NumPy (BSD), Poppler (GPL), Bash (GPL). In the browser: Bootstrap, Swiper, Shuffle, opentype.js (MIT license).

**Attribution notices.** Anyone who runs OwnFonts on another server must keep the “Made with OwnFonts” notice with the link to the source code, and the origin mark of the generated fonts (additional terms under section 7 of the AGPL, in [LICENSING.md](https://github.com/c4p0/OwnFonts/blob/main/LICENSING.md)).

**Name and logo.** “OwnFonts” and the “Of” logo identify this project. The code license does not grant permission to use them: a modified version must use a different name and logo, although it has to state that it is based on OwnFonts.

## 10. Liability

To the extent permitted by law, OwnFonts is not liable for data loss, service interruptions or the use made of generated or shared fonts.

## 11. Changes

We may update these terms; the date above shows the latest version. If the change is important, we will announce it on the site.
