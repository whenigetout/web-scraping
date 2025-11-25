import requests

url = "https://hdqwalls.com/category/girls-wallpapers"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.google.com/",
}

resp = requests.get(url, headers=headers, timeout=20)

print("Status:", resp.status_code)
print("Final URL:", resp.url)
print("Some headers:", dict(list(resp.headers.items())[:10]))
print()
print(resp.text[:500])
