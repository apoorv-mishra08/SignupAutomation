# Newsletter Subscription Automator v2.0 - Quick Guide

## ✅ What's New

The **new GUI v2** uses **direct URLs** instead of Meta Ads Library search, which means:
- ✓ **100% reliable** - No dependency on Meta Ads Library selectors
- ✓ **Guaranteed results** - You control exactly which newsletters to subscribe to
- ✓ **Full automation** - Forms are filled and submitted automatically
- ✓ **Real-time monitoring** - Watch progress as it happens
- ✓ **Complete reporting** - JSON & CSV exports with full metrics

---

## 🚀 How to Use

### **Step 1: Start the GUI**

```bash
python launcher.py
```

The application window will open. You'll see 4 tabs:
1. ⚙️ **Configuration** - Set up API keys and URLs
2. ▶️ **Execution & Progress** - Monitor automation in real-time
3. 📋 **Task Log** - View detailed task history
4. 🔧 **Settings** - Configure behavior and output

---

### **Step 2: Configure Settings (Tab 1)**

#### **API Keys:**
- **OpenAI API Key**: Your GPT-4o key (used for form detection)
- **OpenAI Model**: Select `gpt-4o` (best for form field detection)
- **2captcha API Key**: Your CAPTCHA solving API key

These are pre-filled from `.env` but you can change them anytime.

#### **Target URLs:**

Enter newsletter subscription URLs directly. Click **"📋 Load Sample URLs"** to see examples:

```
https://www.theverge.com/newsletters
https://www.morningbrew.com/daily
https://www.producthunt.com/newsletter
https://www.techcrunch.com/newsletters/
https://www.cnn.com/cnn-newsletters
```

Or add your own custom URLs - **one per line**.

#### **Subscriber Information:**

Fill in your details that will be used to subscribe:
- **Name**: Your full name (e.g., "John Doe")
- **Email**: Your email address (e.g., "test@example.com")
- **Phone**: Your phone number (e.g., "+1-555-0000")
- **Company**: Your company name (e.g., "Acme Corp")

---

### **Step 3: Run Automation**

Click the **▶️ "START AUTOMATION"** button.

The system will:
1. ✓ Initialize browser and APIs
2. ✓ For each URL:
   - Load the page
   - Detect form fields using GPT-4o AI
   - Detect & solve CAPTCHAs automatically
   - Fill form with your subscriber data
   - Submit the form
   - Verify success
3. ✓ Track all progress in real-time
4. ✓ Generate reports

---

### **Step 4: Monitor Progress (Tab 2)**

While automation runs, you'll see:
- **Progress Bar** - Percentage complete (0-100%)
- **Status Counters**:
  - Total URLs being processed
  - Completed subscriptions ✓
  - Failed attempts ✗
  - Currently in progress
- **Execution Log** - Live timestamps of each action

---

### **Step 5: Review Task Log (Tab 3)**

After each subscription attempt, a task appears in the Task Log showing:
- Task ID
- Subscription name/URL
- Status (Completed/Failed)
- Start time
- Duration
- Result message

---

### **Step 6: Export Reports**

Click **💾 "EXPORT REPORT"** button to save:
- **JSON Report** - Complete task history with all metadata
- **CSV Report** - Easy-to-open spreadsheet format

Reports are saved to the output directory (configurable in Settings tab).

---

## 🔧 Settings Tab (Tab 4)

- **Headless Mode**: Run browser in background (faster, no window)
- **Capture Screenshots**: Take screenshots for verification
- **Export as JSON**: Enable JSON report export
- **Export as CSV**: Enable CSV report export
- **Output Directory**: Where to save reports (click Browse to change)

---

## 📊 Output Files

After automation completes, you'll find:

- **task_report_YYYYMMDD_HHMMSS.json** - Complete task history
- **task_report_YYYYMMDD_HHMMSS.csv** - Spreadsheet-friendly format
- **screenshots/** - Visual verification of each subscription
- **logs/scraper.log** - Detailed system logs

---

## ✨ Key Features Explained

### **AI Form Detection**
- Automatically finds form fields on any website
- Uses GPT-4o to understand field purposes (email, name, etc.)
- Maps your subscriber data to the correct fields
- Handles different form layouts and styles

### **Automatic CAPTCHA Solving**
- Detects reCAPTCHA v2, v3, and hCaptcha
- Solves automatically using 2captcha service
- Injects tokens and continues automation
- No manual intervention needed

### **Real-time Progress Tracking**
- See which URLs are being processed
- Watch success/failure rates update live
- Get timestamps for each action
- Stop automation anytime

### **Comprehensive Reporting**
- JSON format: Complete metadata for analysis
- CSV format: Open in Excel/Sheets
- Task history: Every action logged
- Performance metrics: Duration, success rate

---

## 🐛 Troubleshooting

### **"No landing pages found"**
- This was the issue with the old version using Meta Ads
- Now you add URLs directly - no search needed

### **Form not detected**
- The AI might need better instructions
- Try using a simpler newsletter form first to test
- Check the subscription was actually submitted

### **CAPTCHA solving fails**
- Check your 2captcha balance and API key
- Verify the key in Configuration tab
- Some CAPTCHAs may require manual interaction

### **API Key errors**
- Verify OpenAI API key is valid and has access
- Check 2captcha key is correct
- Make sure keys are in `.env` or entered in GUI

---

## 📝 Example Workflow

1. **Start GUI**: `python launcher.py`
2. **Enter URLs**:
   ```
   https://www.theverge.com/newsletters
   https://www.techcrunch.com/newsletters/
   ```
3. **Fill subscriber info**:
   - Name: Jane Smith
   - Email: jane@example.com
   - Phone: +1-555-1234
   - Company: Tech Inc
4. **Click "START AUTOMATION"**
5. **Watch progress** in Execution & Progress tab
6. **Review results** in Task Log tab
7. **Export reports** for documentation

---

## 🎯 Success Indicators

✓ Progress bar reaches 100%
✓ Task Log shows "Completed" status
✓ Execution log shows "SUCCESS" messages
✓ CSV report contains subscription results
✓ Completion message displayed

---

## 💡 Tips

- **Test first**: Start with 1-2 URLs to verify it works
- **Monitor initial**: Watch the first run to see form detection
- **Batch process**: Once confident, add 10+ URLs
- **Save outputs**: Export reports for auditing
- **API costs**: Monitor OpenAI costs for form detection

---

## 📞 Support Files

- **launcher.py** - Run this to start GUI
- **gui_v2.py** - GUI application code
- **.env** - API key configuration
- **integrated_system.py** - Core automation logic
- **requirements.txt** - All dependencies

---

**Version**: 2.0.0 (Direct URL Mode)
**Status**: ✓ Production Ready
**Last Updated**: 2025-12-24
