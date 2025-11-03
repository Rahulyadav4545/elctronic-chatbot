# 🔧 Google API Setup & Troubleshooting

## ✅ Current Status

Your `.env` file has:
```
GEMINI_API_KEY=AIzaSyAftLiODzD4YRHO8OPdrNU2o-W5RpLJUyw
GOOGLE_API_KEY=AIzaSyCFJ3o6kZmiO-9Ozy10Lv97kZhJOFqv5bk
GOOGLE_CX=569379bbb5da845ac
```

## 🔍 How to Verify API is Working

### Step 1: Check Server Logs
When you search, look for these messages in terminal:
```
🔑 GOOGLE_API_KEY: ✅ Present
🔑 GOOGLE_CX: ✅ Present
🔍 Searching Google Shopping for: [your query]
📊 Response Status: 200
✅ Found X real Google Shopping results
```

### Step 2: Common Issues

**Issue 1: API Key Not Enabled**
- Error: `API key not valid`
- Fix: Go to https://console.developers.google.com/
  - Enable "Custom Search API"
  - Wait 2-3 minutes for activation

**Issue 2: CX ID Not Configured for Shopping**
- Error: `No items found`
- Fix: Go to https://cse.google.com/cse/
  - Edit your search engine
  - Enable "Image Search" and "Search the entire web"
  - Add shopping sites to "Sites to search"

**Issue 3: Quota Exceeded**
- Error: `Quota exceeded`
- Fix: Free tier = 100 queries/day
  - Wait 24 hours or upgrade plan

## 🛠️ Testing Your API

### Test 1: Direct API Call
Open PowerShell and run:
```powershell
$apiKey = "AIzaSyCFJ3o6kZmiO-9Ozy10Lv97kZhJOFqv5bk"
$cx = "569379bbb5da845ac"
$query = "laptop"
$url = "https://www.googleapis.com/customsearch/v1?key=$apiKey&cx=$cx&q=$query"
Invoke-RestMethod -Uri $url
```

### Test 2: Check API Status
Visit: https://console.developers.google.com/apis/api/customsearch.googleapis.com/overview

Should show:
- ✅ API Enabled
- ✅ Requests today: X/100

## 📊 Expected Behavior

### With Working API:
- Real product names from Google
- Real shop names (Amazon, Flipkart, etc.)
- Real product images
- Real prices (if available)
- Shopping links

### With Mock Data (Fallback):
- Generic product names
- "Electronics Store" as shop
- Placeholder images
- "Contact for price"

## 🔧 Restart Server After Changes

Always restart server after modifying `.env`:
```bash
# Stop current server (Ctrl+C)
# Then restart:
python app.py
```

## 📞 Still Not Working?

Check terminal output for:
1. `⚠️ Google API credentials not configured` → Keys not loaded
2. `❌ API Error: [message]` → API configuration issue
3. `❌ No Google search results found` → CX not configured properly

## 🎯 Quick Fix Checklist

- [ ] API keys in `.env` file
- [ ] Custom Search API enabled in Google Console
- [ ] Search engine configured at cse.google.com
- [ ] "Search the entire web" enabled
- [ ] Server restarted after changes
- [ ] Check terminal logs for errors
