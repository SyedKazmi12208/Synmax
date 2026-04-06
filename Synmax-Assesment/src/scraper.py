import json
import time
import random
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from src.config import BASE_URL, HEADLESS

USER_DATA_DIR = Path(".playwright-user-data")
COOKIES_FILE = Path("session_cookies.json")
WELL_PAGE_SELECTOR = "span[id*='lblOperator'], span[id*='lblStatus']"

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36"


def build_url(api: str) -> str:
    return f"{BASE_URL}{api}"


def random_delay(min_s=1.5, max_s=3.5):
    time.sleep(random.uniform(min_s, max_s))


def apply_stealth(page):
    page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
        Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
        window.chrome = { runtime: {} };
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) =>
            parameters.name === 'notifications'
                ? Promise.resolve({ state: Notification.permission })
                : originalQuery(parameters);
    """)


def convert_exported_cookie(cookie: dict) -> dict:
    """
    Convert browser-exported cookie format into Playwright add_cookies format.
    """
    converted = {
        "name": cookie["name"],
        "value": cookie["value"],
        "domain": cookie["domain"],
        "path": cookie.get("path", "/"),
        "secure": cookie.get("secure", False),
        "httpOnly": cookie.get("httpOnly", False),
    }

    # Convert expirationDate -> expires
    if "expirationDate" in cookie and cookie["expirationDate"] not in (None, "", 0, -1):
        converted["expires"] = int(cookie["expirationDate"])

    # Convert sameSite if usable
    same_site = str(cookie.get("sameSite", "")).strip().lower()
    if same_site == "lax":
        converted["sameSite"] = "Lax"
    elif same_site == "strict":
        converted["sameSite"] = "Strict"
    elif same_site in ("none", "no_restriction"):
        converted["sameSite"] = "None"
    # if sameSite is "unspecified", skip it entirely

    return converted


def load_cookies(context):
    if not COOKIES_FILE.exists():
        print("  No session_cookies.json found")
        return

    try:
        raw = json.loads(COOKIES_FILE.read_text(encoding="utf-8"))

        if not isinstance(raw, list):
            raise ValueError("Expected cookie file to be a JSON list")

        cookies = [convert_exported_cookie(cookie) for cookie in raw]
        context.add_cookies(cookies)
        print(f"  Loaded {len(cookies)} cookies")

    except Exception as e:
        print(f"  Failed to load cookies: {e}")


def fetch_all_apis(api_list: list[str]) -> dict[str, str]:
    results = {}

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(USER_DATA_DIR),
            headless=HEADLESS,
            user_agent=USER_AGENT,
            args=["--disable-blink-features=AutomationControlled"],
        )

        page = context.new_page()
        apply_stealth(page)

        
        page.goto("https://wwwapps.emnrd.nm.gov", wait_until="domcontentloaded", timeout=60000)

        load_cookies(context)

        for i, api in enumerate(api_list):
            print(f"[{i + 1}/{len(api_list)}] Fetching API {api}...")

            try:
                page.goto(build_url(api), wait_until="domcontentloaded", timeout=60000)

                try:
                    page.wait_for_selector(WELL_PAGE_SELECTOR, timeout=8000)
                except PlaywrightTimeoutError:
                    print("  [SKIP] Expected well data not found. Cookie may be invalid or expired.")
                    results[api] = ""
                    continue

                random_delay()
                results[api] = page.content()
                print("  ✓ Done")

            except PlaywrightTimeoutError:
                print(f"  [TIMEOUT] Skipping {api}")
                results[api] = ""
            except Exception as e:
                print(f"  [ERROR] {api}: {e}")
                results[api] = ""

        context.close()

    return results