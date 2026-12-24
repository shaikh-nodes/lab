
import requests
import time
from bs4 import BeautifulSoup
from winotify import Notification, audio

URL = "https://filmyfly.ml/search.html?search=doomsday"
CHECK_INTERVAL = 30  # seconds

previous_state = False

def check_page():
    try:
        response = requests.get(
            URL,
            headers={
                "User-Agent": "Mozilla/5.0"
            },
            timeout=15
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        page_text = soup.get_text(" ", strip=True).lower()

        # Check whether the page still says no results
        no_results = "no results found" in page_text

        # Look for actual result entries
        results = soup.select("table tr, .post, .video-item, .movie")

        return not no_results and len(results) > 0

    except requests.RequestException as e:
        print(f"Connection error: {e}")
        return False


def notify():
    toast = Notification(
        app_id="Doomsday Monitor",
        title="Doomsday Uploaded!",
        msg="New results detected on FilmyFly!",
        duration="long"
    )
    toast.set_audio(audio.Default, loop=False)
    toast.add_actions(label="Open Website", launch=URL)
    toast.show()


print("Doomsday monitor started...")
print(f"Checking every {CHECK_INTERVAL} seconds")

while True:
    found = check_page()

    if found and not previous_state:
        print("NEW RESULTS DETECTED!")
        notify()
        previous_state = True

    elif not found:
        previous_state = False

    else:
        print("No new results yet...")

    time.sleep(CHECK_INTERVAL)
