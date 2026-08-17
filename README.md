# PDF to Word Converter

A Windows desktop app for converting PDF, Word, image, and text files. It includes a login screen, optional admin user management, and a bundled `.exe` so you can run it without installing Python.

## Features

- **PDF → Word** (`.pdf` to `.docx`)
- **Word → PDF** (`.docx` to `.pdf`; Microsoft Word must be installed)
- **Image → PDF** (`.jpg`, `.jpeg`, `.png`, `.gif`)
- **PDF → Image** (each page saved as `.png`)
- **Text → PDF** (`.txt`, `.rtf`)
- **PDF → Text** (extract text to `.txt`)
- Chinese / English language switch
- Light / dark theme
- Login, register, and admin user management

## Quick start (Windows EXE)

1. Download or copy `release/ConverterApp.exe`.
2. Double-click **ConverterApp.exe**. No Python install is required.
3. Log in, then the converter window opens.

**Default admin account**

| Field | Value |
| --- | --- |
| Username | `admin` |
| Password | `admin123` |

On first run the app creates `users.json` next to the executable. Change the default password after the first login.

## How to convert a file

1. Log in with a **non-admin** account (admin opens user management instead of the converter).
2. Choose an output folder (default is Downloads).
3. Click a conversion menu:
   - **Word ↔ PDF**
   - **Image ↔ PDF**
   - **Text ↔ PDF**
4. Select the source file and wait for the success message.
5. Open the output folder to find the converted file.

You can also drag a file onto the window when drag-and-drop is available.

## Accounts

- **Register** a new user from the login screen.
- **Admin** can add, edit, or delete users (the `admin` account cannot be deleted).
- Regular users are sent to the converter after a successful login.

## Requirements

### Running the EXE

- Windows 10 or later
- Microsoft Word is required only for **Word → PDF**

### Running from source

- Python 3.12+
- Packages listed in `requirements.txt`

```bash
pip install -r requirements.txt
python main.py
```

To open the converter window directly (skip login):

```bash
python converter_app.py
```

## Build a new EXE

```bash
python build_release.py
```

This builds `converter_app.exe`, then packs it into `release/ConverterApp.exe` together with the default user database.

## Project files

| File | Description |
| --- | --- |
| `main.py` | Login and user management |
| `converter_app.py` | Conversion window |
| `build_release.py` | One-click PyInstaller build |
| `release/ConverterApp.exe` | Standalone app for end users |

## Troubleshooting

- **Windows SmartScreen** may warn about an unknown publisher. Choose *Run anyway* if you built or trust this file.
- **Word → PDF fails**: install Microsoft Word and try again.
- **Converter does not open after login**: you signed in as admin. Use a regular user account, or start `converter_app.py` / the bundled converter directly.
- **Forgot admin password**: delete `users.json` next to the EXE and restart. A new default `admin` / `admin123` account is created.

## License

Use and modify this project for personal or internal use.
