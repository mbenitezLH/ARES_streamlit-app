# Quick restart script for testing UI changes
# Clears Python cache and restarts Streamlit

# Kill Python
taskkill /F /IM python.exe 2>$null | Out-Null
Start-Sleep -Seconds 1

# Clear cache
Get-ChildItem -Recurse -Filter "__pycache__" -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Get-ChildItem -Recurse -Filter "*.pyc" -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue

Write-Host "Cache cleared. Starting Streamlit..." -ForegroundColor Green
Write-Host "Open in INCOGNITO window (Ctrl+Shift+N) or hard refresh (Ctrl+Shift+R)" -ForegroundColor Yellow
Write-Host ""

# Start Streamlit
python -m streamlit run ui/streamlit_app.py
