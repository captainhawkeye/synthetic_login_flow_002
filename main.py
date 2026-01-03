from playwright.sync_api import sync_playwright, TimeoutError
from dotenv import load_dotenv
import sys, os

load_dotenv()

APP_URL = os.getenv("APP_URL")
USERNAME = os.getenv("APP_USERNAME")
PASSWORD = os.getenv("APP_PASSWORD")
TIMEOUT = 5000

def validate_env():
    missing = [k for k, v in {
        "APP_URL": APP_URL,
        "APP_USERNAME": USERNAME,
        "APP_PASSWORD": PASSWORD
    }.items() if not v]

    if missing:
        print(f"❌ Missing environment variables: {', '.join(missing)}")
        sys.exit(1)

def testLoginFlow():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        try:
            # Open Login Page
            page.goto(APP_URL, timeout=TIMEOUT)

            # Perform Login
            page.fill("input[name='username']", USERNAME)
            page.fill("input[name='password']", PASSWORD)
            page.click("button[type='submit']")

            # Wait for Post Login Signal
            page.wait_for_selector(
                "text=You are logged in",
                timeout=TIMEOUT
            )

            # Validate URL
            print(f"Current URL after login: {page.url}")

            print("✅ Login Flow PASSED")
            return True
        
        except TimeoutError:
            print("❌ Login Flow FAILED: Timeout waiting for login success")
            page.screenshot(path="login_timeout.png", full_page=True)
            print(f"URL at failure: {page.url}")
            return False
        
        except Exception as e:
            print(f"❌ Login Flow FAILED: {str(e)}")
            page.screenshot(path="login_error.png", full_page=True)
            return False
        
        finally:
            context.close()
            browser.close()

if __name__ == "__main__":
    sys.exit(0 if testLoginFlow() else 1)