"""
Utility functions for web automation
"""
import os
from typing import Optional


def normalize_cookie_domain(domain: str) -> str:
    """Normalize domain to .example.com format for cookie setting (subdomain matching)"""
    # Remove port if present
    domain = domain.split(':')[0]
    # Remove www. prefix if present
    if domain.startswith('www.'):
        domain = domain[4:]
    # Extract base domain (e.g., example.com)
    parts = domain.split('.')
    if len(parts) >= 2:
        base_domain = '.'.join(parts[-2:])  # Get last two parts (e.g., example.com)
    else:
        base_domain = domain
    # Return with leading dot for subdomain matching
    return '.' + base_domain if not base_domain.startswith('.') else base_domain


def read_cookie_header_from_file(cookies_file: str) -> Optional[str]:
    """Read cookie header string from cookies.txt file"""
    if not os.path.exists(cookies_file):
        print(f"  ⚠️  Cookie file not found: {cookies_file}")
        return None
    
    try:
        with open(cookies_file, 'r') as f:
            cookie_string = f.read().strip()
        
        if not cookie_string:
            print(f"  ⚠️  Cookie file is empty: {cookies_file}")
            return None
        
        # cookies.txt format is typically name=value (single line)
        # If it contains multiple cookies separated by '; ', use as-is
        # Otherwise, treat as single cookie
        if '; ' in cookie_string or cookie_string.count('=') > 1:
            # Already in cookie header format
            return cookie_string
        else:
            # Single cookie, return as-is (will be used directly)
            return cookie_string
        
    except Exception as e:
        print(f"  ⚠️  Error reading cookie file: {e}")
        import traceback
        traceback.print_exc()
        return None

