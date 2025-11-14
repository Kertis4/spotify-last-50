import os
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from datetime import datetime


load_dotenv()
# CONFIG
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
REDIRECT_URI = os.getenv("REDIRECT_URI")
SCOPE = "user-read-recently-played playlist-modify-private playlist-modify-public"

def authentication():
    sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri=REDIRECT_URI,
        scope=SCOPE
    ))
    user_id = sp.current_user()['id']
    return user_id,sp


    # Checks if the playlist exist
def check_playlist(sp):
    name = "Last 50 Tracks"
    playlists = sp.current_user_playlists()['items']

    playlist_id = None  
    for item in playlists:
        if item['name'] == name:
            playlist_id = item['id']
            return playlist_id

    # creates the playlist if there is not one
def create_playlist(track_ids,sp, user_id):
    playlist = sp.user_playlist_create(
        user=user_id,
        name="Last 50 Tracks",
        public=True,
        description=f"Automatically updated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}(Via Python Script) playlist of last 50 tracks"
        )
    

    playlist_id = playlist['id']
    print("playlist does not exist, new one made")
    sp.playlist_add_items(playlist_id, track_ids)
    print(f"Added {len(track_ids)} tracks to the playlist")

# gets the last 50 songs
def get_last_songs(sp):
    recent = sp.current_user_recently_played(limit=50)
    track_ids = []
    for item in recent['items']:
        track_ids.append(item['track']['id'])
    return track_ids

# gets the 50 songs currently in the playlist
def get_current_songs(playlist_id, sp):
    results = sp.playlist_items(playlist_id, fields="items.track.id,total")
    current_track_ids = []
    for item in results['items']:
            current_track_ids.append(item['track']['id'])
    return current_track_ids


#Checks if there are any tracks to add
def songs_to_add(track_ids, current_track_ids):
    tracks_to_add = []
    for i, tid in enumerate(track_ids):
        if tid not in current_track_ids and tid != track_ids[i - 1]:
            tracks_to_add.append(tid)
    return tracks_to_add

#Add new tracks at the top if there are any
def update_playlist(tracks_to_add, playlist_id,sp, user_id):
    if len(tracks_to_add) > 0:
        sp.playlist_add_items(playlist_id, tracks_to_add, position=0)
        print(f"Added {len(tracks_to_add)} new tracks")

#Trims playlist to 50 tracks
    results = sp.playlist_items(playlist_id, fields="items.track.id,total")
    all_track_ids = []
    for item in results['items']:
        all_track_ids.append(item['track']['id'])

    if len(all_track_ids) > 50:
        to_remove = []
        for i in range(50, len(all_track_ids)):
            to_remove.append(all_track_ids[i])
        sp.playlist_remove_all_occurrences_of_items(playlist_id, to_remove)
        print(f"Removed {len(to_remove)} old tracks")

#Update playlist description
    sp.user_playlist_change_details(
        user_id,
        playlist_id,
        description=f"Automatically updated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (Via Python Script)"
    )
    

def main():
    user_id, sp = authentication()

    track_ids = get_last_songs(sp)

    playlist_id = check_playlist(sp)

    if not playlist_id:
        playlist_id = create_playlist(track_ids, sp, user_id)
    
    else:
        current_track_ids = get_current_songs(playlist_id, sp)

        tracks_to_add = songs_to_add(track_ids, current_track_ids)

        update_playlist(tracks_to_add,playlist_id,sp, user_id)

    



