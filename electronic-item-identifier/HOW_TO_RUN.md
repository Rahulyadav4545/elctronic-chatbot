# 🚀 How to Run ElectroBot Chatbot - Complete Guide

## ⚡ Quick Start (Easiest Way)

### **Option 1: One-Click Desktop Shortcut**

**First time setup:**
1. Double-click: `CREATE_DESKTOP_SHORTCUT.bat`
2. Wait for "Shortcut created successfully" message
3. Close the window

**Every time you want to use chatbot:**
1. **Double-click desktop icon:** "ElectroBot Chatbot"
2. **Wait 5 seconds** (server starting)
3. **Browser opens automatically** at http://127.0.0.1:5000
4. **Start chatting!**

---

### **Option 2: Direct Batch File**

**Double-click:** `RUN_CHATBOT.bat`

**What happens:**
1. ✅ Activates virtual environment
2. ✅ Starts Flask server
3. ✅ Waits 5 seconds
4. ✅ Opens browser automatically
5. ✅ Ready to use!

---

### **Option 3: Manual Start**

**If batch files don't work:**

1. **Open PowerShell** in project folder
2. **Run these commands:**
   ```powershell
   .\venv\Scripts\activate
   python app.py
   ```
3. **Open browser manually:** http://127.0.0.1:5000

---

## 🔧 Common Issues & Solutions

### **Issue 1: "This file can't be searched"**

**Cause:** Server is not running

**Solution:**
1. Make sure you ran `RUN_CHATBOT.bat` first
2. Wait for "Server started successfully" message
3. Then open browser

---

### **Issue 2: "Port 5000 is already in use"**

**Cause:** Server is already running from before

**Solution:**
```powershell
# Kill all Python processes
taskkill /F /IM python.exe

# Then start again
RUN_CHATBOT.bat
```

---

### **Issue 3: "Virtual environment not found"**

**Cause:** venv folder missing or corrupted

**Solution:**
```powershell
# Recreate virtual environment
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

# Then run chatbot
RUN_CHATBOT.bat
```

---

### **Issue 4: Browser doesn't open automatically**

**Cause:** Default browser not set or blocked

**Solution:**
1. Server will still be running
2. Manually open browser
3. Go to: http://127.0.0.1:5000

---

## 📋 File Guide

### **Files to Use:**

| File | Purpose | When to Use |
|------|---------|-------------|
| `RUN_CHATBOT.bat` | Start server + open browser | Every time you want to use chatbot |
| `CREATE_DESKTOP_SHORTCUT.bat` | Create desktop icon | One time only (first setup) |
| `START_CHATBOT.bat` | Start server only | If you want to open browser manually |
| `RESTART_SERVER.bat` | Restart server | If server crashes or needs refresh |

### **Files NOT to Use:**

| File | Why Not |
|------|---------|
| `app.py` | Technical file, use batch files instead |
| `requirements.txt` | For installation only |
| `.env` | Configuration file, don't touch |

---

## 🎯 Best Practice Workflow

### **Daily Use:**

```
1. Double-click: Desktop icon "ElectroBot Chatbot"
   OR
   Double-click: RUN_CHATBOT.bat

2. Wait 5 seconds

3. Browser opens automatically

4. Start searching for electronics!

5. When done: Close browser + Press Ctrl+C in terminal
```

---

## 💡 Pro Tips

### **Tip 1: Pin to Taskbar**
1. Right-click `RUN_CHATBOT.bat`
2. Send to → Desktop (create shortcut)
3. Drag desktop shortcut to taskbar
4. Now one-click from taskbar!

### **Tip 2: Auto-start on Windows Boot**
1. Press `Win + R`
2. Type: `shell:startup`
3. Copy `RUN_CHATBOT.bat` shortcut here
4. Chatbot starts automatically when PC boots

### **Tip 3: Check if Server is Running**
```
Open browser: http://127.0.0.1:5000

If you see chatbot → Server running ✅
If you see error → Server not running ❌
```

---

## 🆘 Emergency Troubleshooting

### **Nothing works?**

**Complete Reset:**
```powershell
# 1. Kill all Python
taskkill /F /IM python.exe

# 2. Delete venv folder
Remove-Item -Recurse -Force venv

# 3. Recreate environment
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

# 4. Run chatbot
.\RUN_CHATBOT.bat
```

---

## ✅ Success Checklist

Before using chatbot, make sure:

- [ ] Python 3.12+ installed
- [ ] Virtual environment created (`venv` folder exists)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file has API keys
- [ ] No other app using port 5000
- [ ] Firewall allows Python

---

## 📞 Quick Reference

**To Start:** Double-click `RUN_CHATBOT.bat`

**To Stop:** Press `Ctrl + C` in terminal

**To Restart:** Close terminal → Run `RUN_CHATBOT.bat` again

**Browser URL:** http://127.0.0.1:5000

**Server Port:** 5000

---

## 🎉 Summary

**Simplest way to run chatbot:**

1. **First time:** Double-click `CREATE_DESKTOP_SHORTCUT.bat`
2. **Every time:** Double-click desktop icon
3. **That's it!** Browser opens automatically

**No need to remember commands or URLs!** 🚀
