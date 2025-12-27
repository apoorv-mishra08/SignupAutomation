# Newsletter Automation - Production Guide

## 🚀 Running the Application

You have successfully built the standalone executable!

**Location:** `dist/NewsletterAutomation.exe`

You can move this file anywhere on your computer. It does **not** require Python to be installed to run.

## 📦 What's Included
- The complete GUI application
- All automation logic (Meta Ads, Direct URLs)
- AI and CAPTCHA integration
- Configuration and Data files

## ⚠️ Important: Browser Requirements
This application uses **Playwright** to control the browser. 

If you run this on a **new computer** that has never run Playwright before, you may need to install the browsers.
Since this is a standalone app, the easiest way is to ensure the system has the necessary browser binaries.

If you encounter a "Browser not found" error:
1. Open a terminal/command prompt.
2. Run: `playwright install chromium` (if you have Python installed)
   OR
   Ensure Google Chrome or Microsoft Edge is installed on the system.

## 📁 Data & Configuration
The application expects the `data/` folder to exist for saving results.
- `data/subscribers.json`: Subscriber details
- `data/urls.json`: Saved URLs

The application will create `logs/` and `results/` folders automatically in the same directory where the `.exe` is running.

## 🔑 API Keys
The application will look for a `.env` file in the same directory for API keys, or you can enter them in the GUI.
- `OPENAI_API_KEY`
- `CAPTCHA_API_KEY`

## 🛠 Troubleshooting
If the application closes immediately or doesn't start:
1. Open a terminal (PowerShell or CMD).
2. Drag and drop the `.exe` into the terminal and press Enter.
3. You will see any error messages printed there.
