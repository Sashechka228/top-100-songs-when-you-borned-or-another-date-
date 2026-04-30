import os, requests, spotipy
from dotenv import load_dotenv
from bs4 import BeautifulSoup
from spotipy.oauth2 import SpotifyOAuth

load_dotenv()

time_to_travel = input("Which year do you want to travel? Type the date in this format YYYY-MM-DD: ")

URL = f"https://www.billboard.com/charts/hot-100/{time_to_travel}"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36"
}
response = requests.get(URL, headers=headers)
soup = BeautifulSoup(response.content, "html.parser")

songs = [song.getText().strip() for song in soup.select("li ul li h3")]

songs = songs[:100]

for song in songs:
    print(song)

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=os.getenv("SPOTIPY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
    scope="playlist-modify-private",
))
user_id = sp.current_user()["id"]

playlist = sp.current_user_playlist_create(
    name=f"{time_to_travel} Billboard 100",
    public=False
)

playlist_id = playlist["id"]

song_uris = []
year = time_to_travel.split("-")[0]

for song in songs:
    result = sp.search(q=f"track:{song} year:{year}", type="track", limit=1)

    try:
        uri = result["tracks"]["items"][0]["uri"]
        song_uris.append(uri)
    except IndexError:
        print(f"Not found: {song}")

sp.playlist_add_items(playlist_id, song_uris)

print("Playlist created successfully!")