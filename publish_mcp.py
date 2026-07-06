"""
Publish MCP server with SSL verification disabled for corporate network.
Monkey-patches requests library before tool-registry runs.
"""
import sys
import ssl
import warnings

# Disable SSL warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')

# Monkey-patch SSL to disable verification globally
ssl._create_default_https_context = ssl._create_unverified_context

# Monkey-patch requests to disable SSL verification
import requests
original_request = requests.Session.request

def patched_request(self, method, url, **kwargs):
    kwargs['verify'] = False
    return original_request(self, method, url, **kwargs)

requests.Session.request = patched_request

# Now import and run tool-registry CLI
from aif.toolregistry.app import publish_server
import os

os.chdir(r'c:\Users\e485025\ares-ai-intern-challenge\mcp_server')
filepath = 'genesis-tool-registry.json'

print(f"Publishing {filepath} with SSL verification disabled...")
try:
    result = publish_server(file=filepath)
    print("Success!", result)
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
