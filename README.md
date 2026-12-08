# Pibbu · Privacy & Support

Public privacy policy, terms, and support website for Pibbu, operated by **DAWEI**.

Contact: [dw19840929@foxmail.com](mailto:dw19840929@foxmail.com)

## Published addresses

- Privacy policy: https://zdw19840929.github.io/lover/privacy/
- Terms: https://zdw19840929.github.io/lover/terms/
- Support: https://zdw19840929.github.io/lover/support/
- Overview: https://zdw19840929.github.io/lover/

English is the default. Language-specific editions are under `/en/`, `/ja/`, `/zh-Hans/`, and `/zh-Hant/`. Every page includes language navigation.

## Editing and publishing

The complete documents live in `content/*.json`. These four files also generate the offline documents bundled with the iOS app. Keep translations and the update date aligned when practices change.

Run with Python 3.9 or later:

```sh
python3 Scripts/build_privacy_site.py
python3 Scripts/check_privacy_site.py
```

Commit the updated content and `docs/` output. GitHub Pages publishes the **main** branch's **/docs** directory. The policy pages need no JavaScript. The `/join/` invitation page uses local JavaScript to pass the URL fragment to Pibbu after a tap; it does not send the fragment to the server or use cookies, analytics, browser storage or a custom backend. HTTPS is provided by GitHub Pages.

This repository contains public website material. iOS app source and user content are maintained separately. Never add API keys, private messages, or private screenshots to this repository or its public issues.

## App Store Connect

Use `/privacy/` for the Privacy Policy URL and `/support/` for the Support URL. Localized URLs may use the relevant language path. The privacy manifest in the app records required-reason API usage; it does not replace the separate App Privacy questionnaire. Review actual CloudKit and third-party AI data handling when completing that questionnaire.

The site documents current functionality, including user-initiated location sharing, on-device speech recognition, optional AI upload consent, and the distinction between hiding, deleting, leaving, and dissolving a space. It makes no guarantee of immediate widget refreshes, universal hardware support, or deletion of copies already held by other members or providers.
