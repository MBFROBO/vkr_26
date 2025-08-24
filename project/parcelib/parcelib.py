from playwright.sync_api import sync_playwright
import re
from .settings import DOMAIN

def clean_text(text):
    return re.sub(r'\s+', ' ', text).strip()

def scrape_documentation(url):
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(DOMAIN + url, timeout=30000) 

            page.wait_for_selector('main', timeout=15000)

            content = page.locator('main').inner_text() or page.locator('body').inner_text()

            title = page.title()

            browser.close()

            return {
                "url": url,
                "title": title,
                "content": clean_text(content),
                "status": "success"
            }
        except Exception as e:
            return {
                "url": url,
                "error": str(e),
                "status": "failed"
            }