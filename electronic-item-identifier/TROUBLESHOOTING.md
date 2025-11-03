# 🔧 TROUBLESHOOTING - Google API Not Working

## 🚨 Current Problem:
- Mock data showing instead of real Google Shopping results
- Generic images (app icons) instead of real product photos
- "Contact for price" instead of real prices
- "Electronics Store" instead of real shop names (Amazon, Flipkart)

## 🔍 How to Debug:

### Step 1: Check Terminal Output
When you search "laptops", look for these messages:

**✅ GOOD (API Working):**
```
🔑 GOOGLE_API_KEY: ✅ Present
🔑 GOOGLE_CX: ✅ Present
🔍 Searching Google Shopping for: laptops
📊 Response Status: 200
📦 Response Keys: ['items', 'searchInformation']
✅ Found 3 real Google Shopping results
```

**❌ BAD (API Not Working):**
```
🔑 GOOGLE_API_KEY: ✅ Present
🔑 GOOGLE_CX: ✅ Present
🔍 Searching Google Shopping for: laptops
📊 Response Status: 403 or 400
❌ API Error: [error message]
⚠️ Using mock data
```

### Step 2: Common API Errors

**Error 1: "API key not valid"**
- **Cause:** API key is wrong or not enabled
- **Fix:**
  1. Go to https://console.developers.google.com/
  2. Check if "Custom Search API" is ENABLED
  3. Wait 2-3 minutes after enabling
  4. Restart server

**Error 2: "Custom search engine not found"**
- **Cause:** CX ID is wrong or search engine not configured
- **Fix:**
  1. Go to https://cse.google.com/cse/
  2. Click on your search engine
  3. Copy the "Search engine ID" (CX)
  4. Update .env file
  5. Restart server

**Error 3: "Quota exceeded"**
- **Cause:** Free tier limit reached (100 queries/day)
- **Fix:**
  - Wait 24 hours
  - OR upgrade to paid plan

**Error 4: "No items in response"**
- **Cause:** Search engine not configured to search entire web
- **Fix:**
  1. Go to https://cse.google.com/cse/
  2. Edit your search engine
  3. Enable "Search the entire web"
  4. Save and wait 5 minutes

## 🛠️ Quick Fix Steps:

### Option 1: Verify API Keys
```powershell
# Open PowerShell and test API directly
$apiKey = "AIzaSyCFJ3o6kZmiO-9Ozy10Lv97kZhJOFqv5bk"
$cx = "569379bbb5da845ac"
$url = "https://www.googleapis.com/customsearch/v1?key=$apiKey&cx=$cx&q=laptop"
Invoke-RestMethod -Uri $url
```

If you get error, API is not working.

### Option 2: Check API Console
1. Visit: https://console.developers.google.com/apis/api/customsearch.googleapis.com/overview
2. Check if API is ENABLED
3. Check quota usage (should be under 100/day)

### Option 3: Recreate Search Engine
Sometimes the CX ID gets corrupted:
1. Go to https://cse.google.com/cse/
2. Delete old search engine
3. Create new one:
   - Name: "Electronics Search"
   - Search: "Entire web"
   - Image search: ON
4. Copy new CX ID
5. Update .env file
6. Restart server

## 📊 Expected vs Actual:

### ✅ With Working API:
```json
{
  "name": "Dell XPS 15 Laptop",
  "price": "₹89,999",
  "shop": "Amazon",
  "link": "https://amazon.in/...",
  "image_url": "https://m.media-amazon.com/..."
}
```

### ❌ With Mock Data:
```json
{
  "name": "Laptops Electronic Device",
  "price": "Contact for price",
  "shop": "Electronics Store",
  "link": "https://example.com/...",
  "image_url": "https://via.placeholder.com/..."
}
```

## 🎯 Final Checklist:

- [ ] Custom Search API enabled in Google Console
- [ ] API key is correct in .env
- [ ] CX ID is correct in .env
- [ ] Search engine configured to search "entire web"
- [ ] Image search enabled in search engine
- [ ] Quota not exceeded (< 100 queries today)
- [ ] Server restarted after .env changes
- [ ] Terminal shows "✅ Found X real Google Shopping results"

## 💡 Alternative Solution:

If Google API is too complicated, I can switch to:
1. **Amazon Product API** (easier setup)
2. **Flipkart API** (Indian products)
3. **Web scraping** (no API needed)
4. **Enhanced mock data** (with real-looking data)

Let me know which you prefer!
