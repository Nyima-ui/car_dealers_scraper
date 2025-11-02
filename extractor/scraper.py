import re
import asyncio
import random
from loader.loader import load_csv_excel
from utils import write_in_json, clean_text
from patchright.async_api import async_playwright


async def scroll_to_bottom(page):
    results_panel = page.locator('[role="feed"]')

    previous_height = 0
    scroll_pause_time = 3
    max_scrolls = 5
    scroll_count = 0

    while scroll_count < max_scrolls:
        await results_panel.evaluate(
            "element => element.scrollBy(0, element.scrollHeight)"
        )
        await asyncio.sleep(scroll_pause_time)
        end_message = page.locator("text='You\\'ve reached the end of the list.'")
        if await end_message.count() > 0:
            print("✅ Reached end of results")
            break

        current_height = await results_panel.evaluate("element => element.scrollHeight")
        if current_height == previous_height:
            print("✅ No more results loading")
            break

        previous_height = current_height
        scroll_count += 1

    if scroll_count >= max_scrolls:
        print("⚠️ Reached maximum scroll limit")


async def wait_for_panel_to_load(page, previous_name):
    name_element = page.locator("h1.DUwDvf.lfPIob")
    max_wait = 10
    waited = 0
    while waited < max_wait:
        await asyncio.sleep(0.5)
        if await name_element.count() > 0:
            current_name = await name_element.text_content()
        if current_name and current_name != previous_name:
            break
        if previous_name is None and current_name:
            break
        waited += 0.5

    await asyncio.sleep(0.5)


async def get_dealer_name(page):
    name_element = page.locator("h1.DUwDvf.lfPIob")
    if await name_element.count() > 0:
        dealer_name_raw = await name_element.text_content()
        return clean_text(dealer_name_raw)
    return "N/A"


async def get_dealer_location(page):
    address_button = page.locator("button[data-item-id='address']")
    if await address_button.count() > 0:
        location_text = await address_button.text_content()
        removed_markings = location_text[1:]
        return clean_text(removed_markings)
    return "N/A"


async def get_dealer_website(page):
    website_link = page.locator("a[data-item-id='authority']")
    if await website_link.count() > 0:
        website_href = await website_link.get_attribute("href")
        return website_href.strip() if website_href else "N/A"
    return "N/A"


async def get_dealer_phone(page):
    phone_button = page.locator("button[data-item-id*='phone']")
    if await phone_button.count() > 0:
        phone_text = await phone_button.text_content()
        removed_markings = phone_text[1:]
        return clean_text(removed_markings)
    return "N/A"


async def get_dealer_rating(page):
    star_rating = page.locator("div.F7nice span[aria-hidden='true']")
    if await star_rating.count() > 0:
        rating_text = await star_rating.text_content()
        return clean_text(rating_text)
    return "N/A"


async def get_dealer_reviews(page):
    review_elem = page.locator("div.F7nice span[aria-label$='reviews']")
    if await review_elem.count() > 0:
        review_text = await review_elem.text_content()
        removed_parenthesis = re.sub(r"[()]", "", review_text)
        return clean_text(removed_parenthesis)
    return "N/A"


async def extract_single_dealer(page):
    dealer_name = await get_dealer_name(page)

    if dealer_name == "N/A":
        return None

    location = await get_dealer_location(page)
    website = await get_dealer_website(page)
    phone = await get_dealer_phone(page)
    rating = await get_dealer_rating(page)
    reviews = await get_dealer_reviews(page)

    return {
        "name": dealer_name,
        "location": location,
        "website": website,
        "phone": phone,
        "rating": rating,
        "reviews": reviews,
    }


async def extract_data(page):
    car_dealers = page.locator(".Nv2PK.THOPZb.CpccDe")
    count = await car_dealers.count()
    print(f"Found {count} car dealers")
    data = []

    for i in range(count):
        try:
            # Get the current dealer name (if any) to detect panel updates
            name_element = page.locator("h1.DUwDvf.lfPIob")
            previous_name = None
            if await name_element.count() > 0:
                previous_name = await name_element.text_content()

            # Click on the card
            await car_dealers.nth(i).click()

            await wait_for_panel_to_load(page, previous_name)

            dealer_info = await extract_single_dealer(page)

            if dealer_info:
                data.append(dealer_info)
                print(f"Extracted: {dealer_info["name"]}")
            else:
                print(f"⚠️ Skipped card {i+1} - no name found")

            await asyncio.sleep(random.uniform(2, 4))

        except Exception as e:
            print(f"⚠️ Error extracting data from card {i+1}: {e}")
            continue

    return data


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch_persistent_context(
            user_data_dir="/temp/cookies",
            channel="chrome",
            headless=False,
            no_viewport=True,
        )

        try:
            page = await browser.new_page()
            await page.goto("https://www.google.com/maps")
            search_box = page.locator("input#searchboxinput")
            await search_box.fill("car dealers in Dundee, UK")
            await search_box.press("Enter")
            await scroll_to_bottom(page)
            await asyncio.sleep(2)
            data = await extract_data(page)
            write_in_json(data)

            await asyncio.sleep(10)
            await browser.close()

        except Exception as e:
            print(f"Error occurred: {e}")
            raise
        finally:
            load_csv_excel()
            await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
