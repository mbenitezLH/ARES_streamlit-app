"""
Publish MCP server with SSL verification disabled for corporate network.
"""
import os
import ssl
import subprocess

# Disable SSL verification warnings
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Set environment to disable SSL verification
os.environ['PYTHONHTTPSVERIFY'] = '0'
os.environ['CURL_CA_BUNDLE'] = ''
os.environ['REQUESTS_CA_BUNDLE'] = ''

# Also disable Python's SSL verification globally
ssl._create_default_https_context = ssl._create_unverified_context

# Run tool-registry publish
result = subprocess.run(
    [
        r"C:\Users\e485025\AppData\Roaming\Python\Python313\Scripts\tool-registry.exe",
        "publish",
        "--file",
        "genesis-tool-registry.json"
    ],
    cwd=r"c:\Users\e485025\ares-ai-intern-challenge\mcp_server",
    capture_output=True,
    text=True
)

print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr)
print("Return code:", result.returncode)
