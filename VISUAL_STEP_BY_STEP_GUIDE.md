# 📋 VISUAL STEP-BY-STEP SETUP GUIDE

## Newsletter Subscription Automation Tool
### For Beginners on Windows and macOS

---

## TABLE OF CONTENTS

1. Prerequisites Check
2. Download and Navigate
3. Create Virtual Environment
4. Install Packages
5. Install Browser
6. Get OpenAI API Key
7. Create Configuration File
8. Verify Installation
9. Prepare Data Files
10. Run the Tool
11. Understand Results
12. Troubleshooting
13. Cheat Sheet

---

## ✅ PART 1: PREREQUISITES CHECK

### "Do I Have Python?"

#### WINDOWS:
```
STEP 1: Open Command Prompt
├─ Click Windows Start Button
├─ Type: cmd
├─ Click on "Command Prompt"
└─ A black window opens

STEP 2: Check Python
├─ Type: python --version
├─ Press: Enter
└─ You see: "Python 3.9.x" or higher ✓

If error "not recognized":
└─ You need to install Python
   └─ Go to: https://www.python.org/downloads
      └─ Download Python 3.11 or 3.12
         └─ Install it (check "Add Python to PATH")
```

#### MACOS:
```
STEP 1: Open Terminal
├─ Press: Command + Space
├─ Type: Terminal
├─ Press: Enter
└─ White window opens

STEP 2: Check Python
├─ Type: python3 --version
├─ Press: Enter
└─ You see: "Python 3.9.x" or higher ✓

If error "command not found":
└─ You need to install Python
   └─ Method 1: Use Homebrew
      ├─ Install Homebrew first
      │  └─ /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
      └─ Then install Python
         └─ brew install python3.12
   └─ Method 2: Download from python.org
      └─ https://www.python.org/downloads
```

---

## ✅ PART 2: DOWNLOAD AND NAVIGATE

### "Where Do I Put the Project?"

#### Option A: Download Fresh
```
WINDOWS:
1. Open Command Prompt
2. Type: git clone https://github.com/apoorv-mishra08/SignupAutomation.git
3. Wait for download to finish
4. Type: cd SignupAutomation/newsletter_scraper
5. You are now in the project folder

MACOS:
1. Open Terminal
2. Type: git clone https://github.com/apoorv-mishra08/SignupAutomation.git
3. Wait for download to finish
4. Type: cd SignupAutomation/newsletter_scraper
5. You are now in the project folder
```

#### Option B: You Already Have the Folder
```
WINDOWS:
1. Open File Explorer
2. Navigate to your newsletter_scraper folder
3. Right-click in empty space
4. Click: "Open in Terminal" or "Open Command Prompt here"
5. Now you're in the right place

MACOS:
1. Open Terminal
2. Type: cd /path/to/newsletter_scraper
3. Replace /path/to/ with your actual path
4. Press Enter
5. Now you're in the right place
```

**CHECK: You should see these files:**
- cli.py
- config.py
- main.py
- requirements.txt

---

## ✅ PART 3: CREATE VIRTUAL ENVIRONMENT

### "What is a Virtual Environment?"

It's like a sandbox for your project:
- All tools and libraries stay in one place
- Doesn't affect other programs
- Easy to delete and start fresh

### "How Do I Create One?"

#### WINDOWS:
```
STEP 1: Type the command
├─ python -m venv venv
├─ Press: Enter
└─ Folder "venv" appears (takes 20 seconds)

STEP 2: Activate it
├─ Type: venv\Scripts\activate
├─ Press: Enter
└─ You see: (venv) at the start of your prompt ✓

Result:
(venv) C:\Users\YourName\newsletter_scraper>
        ^^^^^^
        This means it's active!
```

#### MACOS:
```
STEP 1: Type the command
├─ python3 -m venv venv
├─ Press: Enter
└─ Folder "venv" appears (takes 20 seconds)

STEP 2: Activate it
├─ Type: source venv/bin/activate
├─ Press: Enter
└─ You see: (venv) at the start of your prompt ✓

Result:
(venv) yourname@macbook newsletter_scraper %
       ^^^^^^
       This means it's active!
```

### IMPORTANT: Remember to Activate Every Time!

When you come back later:

**WINDOWS:**
```
Open Command Prompt in project folder
└─ Type: venv\Scripts\activate
   └─ Press: Enter
      └─ You see: (venv)
```

**MACOS:**
```
Open Terminal
└─ Type: cd /path/to/newsletter_scraper
   └─ Type: source venv/bin/activate
      └─ Press: Enter
         └─ You see: (venv)
```

---

## ✅ PART 4: INSTALL PYTHON PACKAGES

### "What Are Packages?"

Small programs that do specific jobs:
- **playwright** = Controls web browser
- **openai** = Connects to AI
- **python-dotenv** = Manages settings
- Others = Helper tools

### "How Do I Install Them?"

#### WINDOWS and MACOS (Same Command):
```
STEP 1: Make sure you see (venv) in your prompt
└─ If not, activate it first

STEP 2: Type the install command
├─ Type: pip install -r requirements.txt
├─ Press: Enter
└─ Lots of text scrolls by (this is normal!)

Wait: 2-3 minutes

Result: You see "Successfully installed..."
└─ All packages are ready ✓
```

---

## ✅ PART 5: INSTALL BROWSER

### "What Is a Browser?"

Playwright needs a real web browser to control.
We'll install Chromium (similar to Google Chrome).

### "How Do I Install It?"

#### WINDOWS and MACOS (Same Command):
```
STEP 1: Type the command
├─ Type: playwright install chromium
├─ Press: Enter
└─ Download starts

Wait: 3-5 minutes
Download: About 100MB

Result: You see "Downloaded to..."
└─ Browser is installed ✓
```

### If You Get Errors on MACOS:
```
Also run: playwright install-deps chromium
Then run: playwright install chromium
```

---

## ✅ PART 6: GET OPENAI API KEY

### "What Is an API Key?"

A special password that lets you use OpenAI's AI service.

### "How Do I Get One?"

```
STEP 1: Open your web browser
└─ Chrome, Safari, Firefox, etc.

STEP 2: Go to this website
├─ Visit: https://platform.openai.com/api-keys
└─ Or search "OpenAI API Keys"

STEP 3: Sign in or create account
├─ If you have OpenAI account: Click "Log in"
├─ If not: Click "Sign up"
├─ Enter your email
├─ Verify email (check your inbox)
├─ Set a password
└─ You're logged in

STEP 4: Create a new key
├─ Look for: "+ Create new secret key" button
├─ Click it
└─ Wait 1-2 seconds

STEP 5: Copy your key
├─ A new key appears (long text starting with "sk-proj-")
├─ Click the copy icon (small button next to it)
├─ Your key is now copied ✓

Your key looks like:
sk-proj-XXXXXXXXXXXXXXXXXXXXX...
(about 50+ characters long)
```

### ⚠️ SECURITY WARNING

🔒 YOUR API KEY IS SECRET!

NEVER:
- Share it with anyone
- Post it on the internet
- Put it in GitHub without hiding
- Give it to friends

IF YOU ACCIDENTALLY SHARED IT:
1. Go back to OpenAI website
2. Delete that key immediately
3. Create a new one

COSTS:
- About $0.01 to $0.05 per form processed
- You only pay for what you use
- Set spending limits in your account

---

## ✅ PART 7: CREATE CONFIGURATION FILE

### "What Is a Configuration File?"

A file called `.env` that stores your settings (like your API key).

### "How Do I Create It?"

#### WINDOWS:
```
STEP 1: Open Notepad
├─ Click Windows Start
├─ Type: Notepad
├─ Press: Enter
└─ Blank document opens

STEP 2: Copy and paste this text
├─ Copy everything below
└─ Paste into Notepad

─────────────── START COPYING FROM HERE ───────────────
OPENAI_API_KEY=sk-proj-YOUR_KEY_HERE_REPLACE_THIS
OPENAI_MODEL=gpt-4-vision-preview
HEADLESS=true
TIMEOUT=30000
WAIT_FOR_LOAD=5000
MIN_DELAY_BETWEEN_REQUESTS=2
MAX_RETRIES=3
LOG_LEVEL=INFO
─────────────── STOP COPYING HERE ───────────────

STEP 3: Replace the API key
├─ Find: sk-proj-YOUR_KEY_HERE_REPLACE_THIS
├─ Delete it
├─ Paste your actual API key there
└─ Make sure it's complete (very long text)

STEP 4: Save the file
├─ Click: File → Save As
├─ In "File name" field, type: .env
│  └─ Important: Include the dot (.)
├─ Make sure "Save as type" is: All Files (*.*)
├─ Click browse to select your newsletter_scraper folder
└─ Click: Save

RESULT: File is saved as ".env"
└─ It should appear in your newsletter_scraper folder
```

#### MACOS:
```
STEP 1: Open Terminal
└─ (You already have Terminal open)

STEP 2: Create the file
├─ Type: nano .env
├─ Press: Enter
└─ Text editor opens in Terminal

STEP 3: Paste the configuration
├─ Copy this text:

OPENAI_API_KEY=sk-proj-YOUR_KEY_HERE_REPLACE_THIS
OPENAI_MODEL=gpt-4-vision-preview
HEADLESS=true
TIMEOUT=30000
WAIT_FOR_LOAD=5000
MIN_DELAY_BETWEEN_REQUESTS=2
MAX_RETRIES=3
LOG_LEVEL=INFO

├─ Right-click in the nano editor
├─ Click: Paste (or Command+V)
└─ Text appears in editor

STEP 4: Replace the API key
├─ Find: sk-proj-YOUR_KEY_HERE_REPLACE_THIS
├─ Delete it
├─ Type your actual API key
└─ Make sure it's complete

STEP 5: Save and exit
├─ Press: Ctrl+X
├─ When asked "Save modified buffer?", type: y
├─ Press: Enter to confirm
└─ You're back to Terminal

RESULT: File is created as ".env"
```

### Understanding Each Setting

| Setting | Value | Meaning |
|---------|-------|---------|
| OPENAI_API_KEY | sk-... | Your API key (REQUIRED) |
| OPENAI_MODEL | gpt-4-vision-preview | AI model (use this) |
| HEADLESS | true | Run browser in background |
| TIMEOUT | 30000 | Max wait time (milliseconds) |
| WAIT_FOR_LOAD | 5000 | Wait after page loads |
| MIN_DELAY | 2 | Seconds between requests |
| MAX_RETRIES | 3 | Retry attempts if fails |
| LOG_LEVEL | INFO | Logging detail level |

---

## ✅ PART 8: VERIFY INSTALLATION

### "Does Everything Work?"

```
STEP 1: Make sure (venv) is visible
└─ If not, activate: venv\Scripts\activate (Windows)
   or: source venv/bin/activate (macOS)

STEP 2: Type this command
├─ Type: python cli.py config
├─ Press: Enter
└─ Output appears

STEP 3: Check the output
├─ You should see:
│  Current Configuration:
│  --------------------------------------------------
│  headless                       True
│  timeout                        30000
│  wait_for_load                  5000
│  min_delay                      2
│  max_retries                    3
│  --------------------------------------------------
│  Log Level: INFO
│  OpenAI API Key: ✓ Set
│
└─ If you see "✓ Set" next to API Key = SUCCESS! ✓

IF YOU SEE "✗ Not Set":
└─ Your API key isn't configured
   ├─ Check .env file exists in newsletter_scraper folder
   ├─ Open .env and verify API key is there
   ├─ Make sure no extra spaces
   └─ Try command again
```

---

## ✅ PART 9: PREPARE DATA FILES

### "What Files Do I Need?"

Two JSON files with:
1. **subscribers.json** - List of people
2. **urls.json** - List of websites

### Quick Option: Create Examples (30 seconds)

```
WINDOWS and MACOS (Same):
├─ Type: python cli.py init
├─ Press: Enter
└─ Done! Files created automatically

Files created:
├─ data/subscribers.json
└─ data/urls.json

Skip to Part 10 (Running the Tool)
```

### Manual Option: Create Your Own Files

#### Create subscribers.json

```
WINDOWS:
1. Open Notepad
2. Copy and paste:

[
  {
    "name": "John Doe",
    "email": "john@example.com",
    "company": "Acme Corp"
  },
  {
    "name": "Jane Smith",
    "email": "jane@example.com",
    "company": "Tech Corp"
  }
]

3. Change names and emails to real people
   - Keep the format exactly the same
   - Each person needs: name, email, company
   - Email must look like: name@example.com

4. File → Save As
5. Filename: subscribers.json
6. Navigate to: newsletter_scraper\data\
7. If data folder doesn't exist, create it
8. Click Save

MACOS:
1. Open Terminal
2. Type: nano data/subscribers.json
3. Paste the JSON above
4. Change names and emails
5. Press Ctrl+X, type y, press Enter
```

#### Create urls.json

```
WINDOWS:
1. Open Notepad
2. Copy and paste:

[
  "https://example.com/newsletter",
  "https://blog.sample.com/subscribe",
  "https://company.io/email-signup"
]

3. Replace with real website URLs
   - Each URL should have a newsletter signup form
   - URLs must start with https://
   - Keep the quotes and commas

4. File → Save As
5. Filename: urls.json
6. Navigate to: newsletter_scraper\data\
7. Click Save

MACOS:
1. Open Terminal
2. Type: nano data/urls.json
3. Paste the JSON above
4. Replace with real URLs
5. Press Ctrl+X, type y, press Enter
```

### Where to Find Newsletter URLs

```
On any website:
1. Look for links like:
   - "Newsletter"
   - "Subscribe"
   - "Email Signup"
   - "Stay Updated"

2. Usually at the bottom of the page (footer)

3. Common URL patterns:
   - example.com/newsletter
   - example.com/subscribe
   - example.com/email-signup
   - example.com/contact

4. Click the link and copy the URL from browser address bar
```

---

## ✅ PART 10: RUN THE TOOL

### IMPORTANT FIRST!

Before every run, make sure:

```
You see (venv) at the start of your prompt

If you don't see it:

WINDOWS:
└─ Type: venv\Scripts\activate
   └─ Press: Enter

MACOS:
└─ Type: source venv/bin/activate
   └─ Press: Enter
```

### Option A: Test with ONE Website First

```
COMMAND (copy and paste):
python cli.py single -url "https://example.com/subscribe" -n "Test User" -e "test@example.com" --ai

REPLACE:
├─ "https://example.com/subscribe" → real website with signup form
├─ "Test User" → real person's name
└─ "test@example.com" → real email address

WINDOWS: Type it all on one line
MACOS: You can use backslash to continue on next line

WHAT HAPPENS:
1. Browser opens in background
2. Visits the website
3. Uses AI to find form fields
4. Fills in name, email
5. Clicks submit
6. Reports success or failure

YOU SEE:
├─ ✓ SUCCESS
├─ ✗ FAILED (with error message)
└─ Time taken

TEST FIRST BEFORE PROCESSING MANY!
```

### Option B: Process MANY People and Websites

```
COMMAND:
python cli.py batch -u data/urls.json -s data/subscribers.json --ai

WHAT HAPPENS:
1. Reads your subscribers.json file
2. Reads your urls.json file
3. For each person and each URL:
   - Visits the website
   - Detects the form
   - Fills it with person's info
   - Submits
   - Records result

TIMING:
- 1 person × 1 URL = 30 seconds
- 10 people × 5 URLs = 2500 forms = ~1.5 hours
- Be patient!

YOU SEE:
Summary showing:
├─ How many succeeded
├─ How many failed
├─ Success percentage
└─ Detailed results

Optional: Add screenshots for debugging:
python cli.py batch -u data/urls.json -s data/subscribers.json --ai --screenshots
```

---

## ✅ PART 11: UNDERSTAND RESULTS

### Where to Find Results

```
Results appear in 3 places:

1. TERMINAL (right on screen):
   Shows success/failure summary

2. LOG FILE:
   Location: logs/scraper.log
   Shows every detail of what happened

3. RESULTS FILE:
   Location: data/subscriptions.jsonl
   Each line is one result with all details
```

### Read the Log File

```
WINDOWS:
├─ Type: type logs\scraper.log
└─ Press: Enter

MACOS:
├─ Type: cat logs/scraper.log
└─ Press: Enter

You see:
2025-01-15 10:30:45 - Newsletter Scraper started
2025-01-15 10:30:50 - Processing: john@example.com
2025-01-15 10:30:55 - Form detected with AI
2025-01-15 10:31:00 - Form submitted successfully
2025-01-15 10:31:05 - Newsletter Scraper completed

Lines with:
├─ SUCCESS = form was filled and submitted
├─ FAILED = something went wrong
├─ ERROR = error message explaining problem
└─ Each timestamp shows exactly when it happened
```

### Read the Results File

```
WINDOWS:
├─ Type: type data\subscriptions.jsonl
└─ Press: Enter

MACOS:
├─ Type: cat data/subscriptions.jsonl
└─ Press: Enter

You see lines like:
{"url":"https://example.com","email":"john@example.com","success":true,"method":"ai","timestamp":"2025-01-15T10:30:45"}

Each line contains:
├─ url = website that was visited
├─ email = person who was subscribed
├─ success = true (worked) or false (didn't work)
├─ method = how it was detected (ai or heuristic)
└─ timestamp = exact time when it happened
```

---

## ✅ PART 12: TROUBLESHOOTING

### Problem 1: "OPENAI_API_KEY not set"

```
Reason: API key is missing or wrong

Check:
1. .env file exists in your newsletter_scraper folder
2. It's not named ".env.txt" or ".env.bak"
3. Inside .env, the line is: OPENAI_API_KEY=sk-proj-XXX...
4. No spaces around the equals sign
5. No quotes around the key
6. The entire key is there (very long)

Fix:
1. Edit .env file
2. Check format carefully
3. Resave it
4. Try: python cli.py config
```

### Problem 2: "ModuleNotFoundError: No module named 'playwright'"

```
Reason: Playwright package not installed

Fix:
1. Type: pip install -r requirements.txt
2. Wait for installation to finish
3. Type: playwright install chromium
4. Wait for browser to install
5. Try your command again
```

### Problem 3: "No such file or directory: data/urls.json"

```
Reason: Your data files don't exist

Fix:
Method 1 (Easy):
1. Type: python cli.py init
2. This creates example files automatically

Method 2 (Manual):
1. Create data folder if missing
2. Create urls.json in it
3. Create subscribers.json in it
4. Put your data in these files
```

### Problem 4: Forms Not Being Detected

```
Reason: AI can't find the form fields

Fixes:
1. Make sure you use --ai flag:
   python cli.py ... --ai

2. Increase timeout in .env:
   TIMEOUT=60000
   WAIT_FOR_LOAD=10000

3. Take screenshots:
   python cli.py batch ... --ai --screenshots
   Check screenshots/ folder to see what tool sees

4. Check if website blocks automation
   Visit the website manually to verify form works
```

### Problem 5: "Connection refused" or Timeout

```
Reason: Can't connect to website

Check:
1. Internet connection is working
2. URL is valid (visit it in your browser)
3. Website is not blocked by firewall
4. Website isn't blocking automation

Fixes:
1. Try different website first
2. Increase timeout in .env:
   TIMEOUT=60000
3. Wait and try again (website might be down)
```

### Problem 6: Getting Rate-Limited

```
Reason: Website thinks you're attacking it

Symptoms:
├─ Forms not loading
├─ Getting "Too many requests" error
└─ Captcha appearing

Fix:
Increase delay between requests in .env:
├─ Change: MIN_DELAY_BETWEEN_REQUESTS=2
├─ To: MIN_DELAY_BETWEEN_REQUESTS=5
└─ Or even: MIN_DELAY_BETWEEN_REQUESTS=10

This slows down the process but is more respectful.
```

---

## ✅ PART 13: QUICK COMMAND CHEAT SHEET

### Setup (One Time)

```
python -m venv venv
venv\Scripts\activate (Windows) OR source venv/bin/activate (macOS)
pip install -r requirements.txt
playwright install chromium
```

### Configuration (One Time)

```
Create .env file with:
OPENAI_API_KEY=sk-proj-YOUR_KEY
OPENAI_MODEL=gpt-4-vision-preview
HEADLESS=true
TIMEOUT=30000
WAIT_FOR_LOAD=5000
MIN_DELAY_BETWEEN_REQUESTS=2
MAX_RETRIES=3
LOG_LEVEL=INFO
```

### Before Each Run

```
Make sure (venv) is visible in prompt
If not: venv\Scripts\activate (Windows)
If not: source venv/bin/activate (macOS)
```

### Commands to Run

```
Show configuration:
python cli.py config

Create example files:
python cli.py init

Test one website:
python cli.py single -url "URL" -n "Name" -e "email@example.com" --ai

Process all:
python cli.py batch -u data/urls.json -s data/subscribers.json --ai

With screenshots:
python cli.py batch -u data/urls.json -s data/subscribers.json --ai --screenshots
```

### View Results

```
Console summary: Already shows when command finishes

Detailed log:
type logs\scraper.log (Windows)
cat logs/scraper.log (macOS)

Results file:
type data\subscriptions.jsonl (Windows)
cat data/subscriptions.jsonl (macOS)

Screenshots:
Open screenshots/ folder in File Explorer (Windows)
Open screenshots/ folder in Finder (macOS)
```

---

## 🎉 YOU'RE ALL SET!

You can now:
✅ Subscribe people to newsletters automatically
✅ Process multiple websites at once
✅ Track success and failures
✅ Debug any problems
✅ Run this whenever you want

### To Get Started:

```
1. Make sure (venv) is visible
2. Run: python cli.py batch -u data/urls.json -s data/subscribers.json --ai
3. Wait for completion
4. Check results
```

### Cost Reminder:
- $0.01 to $0.05 per form
- Only pay for what you use
- Test small amounts first

### If You Have Questions:
1. Check Troubleshooting above
2. Check logs/scraper.log
3. Check screenshots/ folder
4. Read README.md in project

---

**Print this page and keep it handy!**
**Version 1.0 | Last Updated: January 2025**
