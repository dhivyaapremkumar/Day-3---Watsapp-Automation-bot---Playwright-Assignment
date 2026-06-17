from playwright.sync_api import sync_playwright
import pandas as pd
import random
import time
import json
import os
from datetime import datetime

# -------------------------
# CONFIG
# -------------------------

EXCEL_FILE = "contacts.xlsx"

TODAY = datetime.now().strftime("%Y-%m-%d")

JSON_REPORT = f"whatsapp_report_{TODAY}.json"
EXCEL_REPORT = f"whatsapp_report_{TODAY}.xlsx"

SCREENSHOT_FOLDER = "screenshots"

os.makedirs(SCREENSHOT_FOLDER, exist_ok=True)

# -------------------------
# RANDOM HUMAN DELAY
# -------------------------

def human_delay():
    time.sleep(random.uniform(2, 5))

# -------------------------
# MAIN
# -------------------------

results = []

with sync_playwright() as p:

    browser = p.chromium.launch(
        headless=False
    )

    context = browser.new_context()

    page = context.new_page()

    page.goto("https://web.whatsapp.com")

    print("Scan QR if required...")

    #page.wait_for_selector(
        #'[contenteditable="true"]',
        #timeout=120000
    #)page.wait_for_timeout(10000)

    print("URL:", page.url)
    print("Title:", page.title())

    page.screenshot(path="whatsapp_debug.png")

    #input("Check the browser and press Enter...")
    page.wait_for_selector("#side", timeout=180000)

    print("WhatsApp fully loaded")
    print("WhatsApp Ready")
    print("Current URL:", page.url)
    all_textboxes = page.locator('[role="textbox"]')

    print("Textboxes:",all_textboxes.count()
)

    for i in range(all_textboxes.count()):
             print(i,all_textboxes.nth(i).get_attribute("aria-label")
    )
    df = pd.read_excel(EXCEL_FILE)
    print("Columns found:")
    print(df.columns.tolist())
    for _, row in df.iterrows():

        name = str(row["Name"]).strip()
        phone = str(row["Phone"]).strip()

        template = str(row["Message"])

        message = template.replace(
            "{name}",
            name
        )

        status = "Failed"

        last_messages = []

        screenshot_path = ""

        try:

            print(f"Processing {name}")
            #chat_url = f"https://web.whatsapp.com/send?phone={phone}"
            #print("Opening:", chat_url)

            #page.goto(chat_url)

            #page.wait_for_timeout(10000)
            search_box = page.locator('[role="textbox"]').first

            search_box.click()

# Clear existing text
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")

            search_box.fill(name)

            page.wait_for_timeout(3000)

            page.keyboard.press("Enter")

            print(f"Opened chat for {name}")
            editable = page.locator('[contenteditable="true"]')

            print("Editable count:", editable.count())

            for i in range(editable.count()):
               try:
                print(f"Editable {i}:",editable.nth(i).get_attribute("aria-label")
        )
               except Exception as e:
                print(f"Editable {i}: No aria-label")

            page.screenshot(path="chat_screen.png",full_page=True
)

            page.screenshot(path=f"debug_{name}.png")
            # Search Box
            print("URL:", page.url)

            page.screenshot(
            path="before_search.png"
)

            print("Screenshot saved")
            #page.goto( f"https://web.whatsapp.com/send?phone={phone}")

           # page.wait_for_timeout(5000)

            #human_delay()

            # Message Box

            message_box = page.locator(
    'footer [contenteditable="true"]'
)

            message_box.wait_for(
            timeout=30000
)

            message_box.click()

            message_box.fill(message)
            page.wait_for_timeout(2000)
            human_delay()

            page.keyboard.press("Enter")
            page.wait_for_timeout(2000)
            human_delay()

            status = "Sent"

            # Screenshot

            screenshot_path = os.path.join(
                SCREENSHOT_FOLDER,
                f"{name}_{TODAY}.png"
            )

            page.screenshot(
                path=screenshot_path
            )

            # Extract last 3 incoming messages

            messages = page.locator('#main [data-pre-plain-text]')

            count = messages.count()

            print("Messages found:", count)

            last_messages = []

            for i in range(max(0, count - 3), count):
             try:
               text = messages.nth(i).inner_text()
               last_messages.append(text)
             except Exception as e:
              pass

            print("Last Messages:", last_messages)

        except Exception as e:

            status = f"Failed: {str(e)}"

            print(status)

        results.append({

            "name": name,
            "phone": phone,
            "status": status,
            "last_3_messages": last_messages,
            "screenshot": screenshot_path

        })

        human_delay()

    browser.close()

# -------------------------
# JSON REPORT
# -------------------------

with open(
    JSON_REPORT,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        results,
        f,
        indent=4,
        ensure_ascii=False
    )

# -------------------------
# EXCEL REPORT
# -------------------------

summary = []

for r in results:

    summary.append({

        "Name": r["name"],
        "Phone": r["phone"],
        "Status": r["status"]

    })

pd.DataFrame(summary).to_excel(
    EXCEL_REPORT,
    index=False
)

print("\nDone!")
print(JSON_REPORT)
print(EXCEL_REPORT)