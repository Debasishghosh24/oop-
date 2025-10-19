from datetime import datetime, timedelta
from typing import List, Dict, Optional, Set
from enum import Enum
from collections import defaultdict, Counter
import random


class SubscriptionTier(Enum):
    """Subscription tiers for users"""
    FREE = "Free"
    PREMIUM = "Premium"
    FAMILY = "Family"
    STUDENT = "Student"


class RepeatMode(Enum):
    """Repeat modes for playback"""
    OFF = "Off"
    ONE = "Repeat One"
    ALL = "Repeat All"


class Artist:
    """Represents a music artist"""
    
    def __init__(self, artist_id: str, name: str, genre: str):
        self.artist_id = artist_id
        self.name = name
        self.genre = genre
        self.albums_list: List['Album'] = []
        self.followers: Set['User'] = set()
        self.monthly_listeners: Set['User'] = set()  # Users who played songs this month
    
    def add_album(self, album: 'Album'):
        """Add an album to artist's discography"""
        if album not in self.albums_list:
            self.albums_list.append(album)
    
    def get_total_plays(self) -> int:
        """Get total plays across all songs"""
        total = 0
        for album in self.albums_list:
            for song in album.songs_list:
                total += song.play_count
        return total
    
    def calculate_royalties(self, rate_per_play: float = 0.004) -> float:
        """
        Calculate royalty payments based on play count
        Default rate: $0.004 per stream
        """
        total_plays = self.get_total_plays()
        return total_plays * rate_per_play
    
    def get_follower_count(self) -> int:
        """Get number of followers"""
        return len(self.followers)
    
    def get_monthly_listeners_count(self) -> int:
        """Get count of unique monthly listeners"""
        return len(self.monthly_listeners)
    
    def __repr__(self) -> str:
        return f"Artist({self.name}, {self.genre})"
    
    def __hash__(self):
        return hash(self.artist_id)
    
    def __eq__(self, other):
        if isinstance(other, Artist):
            return self.artist_id == other.artist_id
        return False


class Song:
    """Represents a single song"""
    
    def __init__(self, song_id: str, title: str, artist: Artist, 
                 duration: int, album: Optional['Album'] = None):
        self.song_id = song_id
        self.title = title
        self.artist = artist
        self.duration = duration  # Duration in seconds
        self.album = album
        self.play_count = 0
        self.likes: Set['User'] = set()
        self.play_history: List[Dict] = []  # Track when and by whom
    
    def play(self, user: 'User'):
        """Record a play of this song"""
        self.play_count += 1
        self.play_history.append({
            'user': user,
            'timestamp': datetime.now()
        })
        # Add user to artist's monthly listeners
        self.artist.monthly_listeners.add(user)
    
    def like(self, user: 'User'):
        """User likes this song"""
        self.likes.add(user)
    
    def unlike(self, user: 'User'):
        """User unlikes this song"""
        if user in self.likes:
            self.likes.remove(user)
    
    def get_likes_count(self) -> int:
        """Get number of likes"""
        return len(self.likes)
    
    def get_duration_formatted(self) -> str:
        """Get formatted duration (MM:SS)"""
        minutes = self.duration // 60
        seconds = self.duration % 60
        return f"{minutes}:{seconds:02d}"
    
    def __repr__(self) -> str:
        return f"Song({self.title}, {self.artist.name}, {self.get_duration_formatted()})"
    
    def __hash__(self):
        return hash(self.song_id)
    
    def __eq__(self, other):
        if isinstance(other, Song):
            return self.song_id == other.song_id
        return False


class Album:
    """Represents an album (COMPOSITION: Album contains Songs)"""
    
    def __init__(self, album_id: str, title: str, artist: Artist, 
                 release_date: datetime):
        self.album_id = album_id
        self.title = title
        self.artist = artist
        self.release_date = release_date
        # COMPOSITION: Album HAS-MANY Songs
        self.songs_list: List[Song] = []
        
        # Add album to artist's discography
        artist.add_album(self)
    
    def add_song(self, song: Song):
        """Add a song to the album"""
        if song not in self.songs_list:
            self.songs_list.append(song)
            song.album = self
    
    def get_total_duration(self) -> int:
        """Calculate total album duration in seconds"""
        return sum(song.duration for song in self.songs_list)
    
    def get_total_duration_formatted(self) -> str:
        """Get formatted total duration (HH:MM:SS)"""
        total_seconds = self.get_total_duration()
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        
        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        return f"{minutes}:{seconds:02d}"
    
    def get_total_plays(self) -> int:
        """Get total plays for all songs in album"""
        return sum(song.play_count for song in self.songs_list)
    
    def __repr__(self) -> str:
        return f"Album({self.title}, {self.artist.name}, {len(self.songs_list)} songs)"


class Playlist:
    """
    Represents a playlist (COMPOSITION: Playlist contains Songs)
    Implements __iter__ for iterating through songs
    """
    
    def __init__(self, playlist_id: str, name: str, creator: 'User', 
                 is_public: bool = True):
        self.playlist_id = playlist_id
        self.name = name
        self.creator = creator
        self.is_public = is_public
        # COMPOSITION: Playlist HAS-MANY Songs
        self.songs: List[Song] = []
        self.followers: Set['User'] = set()
        self.collaborators: Set['User'] = set()  # Users who can add songs
        self.created_date = datetime.now()
        
        # Playback state
        self.current_index = 0
        self.is_shuffled = False
        self.shuffle_order: List[int] = []
        self.repeat_mode = RepeatMode.OFF
    
    def add_song(self, song: Song, user: 'User'):
        """
        Add a song to playlist
        Only creator and collaborators can add
        """
        if user == self.creator or user in self.collaborators:
            self.songs.append(song)
            return True
        return False
    
    def remove_song(self, song: Song, user: 'User'):
        """Remove a song from playlist"""
        if user == self.creator or user in self.collaborators:
            if song in self.songs:
                self.songs.remove(song)
                return True
        return False
    
    def add_collaborator(self, user: 'User'):
        """Add a collaborator to the playlist"""
        if self.creator == user:
            return  # Creator is already implicitly a collaborator
        self.collaborators.add(user)
    
    def remove_collaborator(self, user: 'User'):
        """Remove a collaborator"""
        if user in self.collaborators:
            self.collaborators.remove(user)
    
    def follow(self, user: 'User'):
        """User follows this playlist"""
        self.followers.add(user)
    
    def unfollow(self, user: 'User'):
        """User unfollows this playlist"""
        if user in self.followers:
            self.followers.remove(user)
    
    def get_total_duration(self) -> int:
        """Get total duration of all songs"""
        return sum(song.duration for song in self.songs)
    
    def get_follower_count(self) -> int:
        """Get number of followers"""
        return len(self.followers)
    
    # ========== PLAYBACK FEATURES ==========
    
    def shuffle(self):
        """Enable shuffle mode"""
        self.is_shuffled = True
        # Create randomized index order
        self.shuffle_order = list(range(len(self.songs)))
        random.shuffle(self.shuffle_order)
        self.current_index = 0
    
    def unshuffle(self):
        """Disable shuffle mode"""
        self.is_shuffled = False
        self.shuffle_order = []
        self.current_index = 0
    
    def set_repeat_mode(self, mode: RepeatMode):
        """Set repeat mode"""
        self.repeat_mode = mode
    
    def get_current_song(self) -> Optional[Song]:
        """Get the current song based on playback state"""
        if not self.songs:
            return None
        
        if self.is_shuffled:
            if self.current_index < len(self.shuffle_order):
                actual_index = self.shuffle_order[self.current_index]
                return self.songs[actual_index]
        else:
            if self.current_index < len(self.songs):
                return self.songs[self.current_index]
        
        return None
    
    def next_song(self) -> Optional[Song]:
        """Get next song respecting repeat mode"""
        if not self.songs:
            return None
        
        if self.repeat_mode == RepeatMode.ONE:
            # Stay on current song
            return self.get_current_song()
        
        # Move to next
        self.current_index += 1
        
        # Check if we've reached the end
        song_count = len(self.shuffle_order) if self.is_shuffled else len(self.songs)
        
        if self.current_index >= song_count:
            if self.repeat_mode == RepeatMode.ALL:
                self.current_index = 0  # Loop back to start
            else:
                return None  # End of playlist
        
        return self.get_current_song()
    
    def previous_song(self) -> Optional[Song]:
        """Get previous song"""
        if not self.songs:
            return None
        
        self.current_index -= 1
        
        if self.current_index < 0:
            if self.repeat_mode == RepeatMode.ALL:
                song_count = len(self.shuffle_order) if self.is_shuffled else len(self.songs)
                self.current_index = song_count - 1
            else:
                self.current_index = 0
        
        return self.get_current_song()
    
    # ========== ITERATOR IMPLEMENTATION ==========
    
    def __iter__(self):
        """Make playlist iterable - iterate through songs"""
        self._iter_index = 0
        return self
    
    def __next__(self) -> Song:
        """Get next song in iteration"""
        if self._iter_index < len(self.songs):
            song = self.songs[self._iter_index]
            self._iter_index += 1
            return song
        else:
            raise StopIteration
    
    def __len__(self):
        """Get number of songs in playlist"""
        return len(self.songs)
    
    def __repr__(self) -> str:
        return f"Playlist({self.name}, {len(self.songs)} songs, {self.get_follower_count()} followers)"


class ListeningHistory:
    """Track user's listening history"""
    
    def __init__(self):
        self.history: List[Dict] = []  # [{song, timestamp, duration_played}]
    
    def add_play(self, song: Song, duration_played: int):
        """Record a song play"""
        self.history.append({
            'song': song,
            'timestamp': datetime.now(),
            'duration_played': duration_played
        })
    
    def get_recent_plays(self, count: int = 50) -> List[Song]:
        """Get recently played songs"""
        recent = self.history[-count:] if len(self.history) > count else self.history
        return [entry['song'] for entry in recent]
    
    def get_total_listening_time(self) -> int:
        """Get total listening time in seconds"""
        return sum(entry['duration_played'] for entry in self.history)
    
    def get_plays_in_period(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Get plays within a time period"""
        return [entry for entry in self.history 
                if start_date <= entry['timestamp'] <= end_date]


class OfflineDownloads:
    """Manage offline downloads based on subscription tier"""
    
    # Download limits by subscription tier
    DOWNLOAD_LIMITS = {
        SubscriptionTier.FREE: 0,
        SubscriptionTier.STUDENT: 1000,
        SubscriptionTier.PREMIUM: 10000,
        SubscriptionTier.FAMILY: 10000
    }
    
    def __init__(self, user: 'User'):
        self.user = user
        self.downloaded_songs: Set[Song] = set()
    
    def can_download(self, song: Song) -> bool:
        """Check if user can download more songs"""
        limit = self.DOWNLOAD_LIMITS.get(self.user.subscription_tier, 0)
        return len(self.downloaded_songs) < limit
    
    def download_song(self, song: Song) -> bool:
        """Download a song for offline listening"""
        if self.can_download(song):
            self.downloaded_songs.add(song)
            return True
        return False
    
    def remove_download(self, song: Song):
        """Remove a downloaded song"""
        if song in self.downloaded_songs:
            self.downloaded_songs.remove(song)
    
    def get_download_count(self) -> int:
        """Get number of downloaded songs"""
        return len(self.downloaded_songs)
    
    def get_download_limit(self) -> int:
        """Get download limit for user's tier"""
        return self.DOWNLOAD_LIMITS.get(self.user.subscription_tier, 0)
    
    def get_available_downloads(self) -> int:
        """Get remaining download slots"""
        return self.get_download_limit() - self.get_download_count()


class User:
    """Represents a user of the music streaming service"""
    
    def __init__(self, user_id: str, name: str, subscription_tier: SubscriptionTier):
        self.user_id = user_id
        self.name = name
        self.subscription_tier = subscription_tier
        self.playlists: List[Playlist] = []
        self.listening_history = ListeningHistory()
        self.liked_songs: Set[Song] = set()
        self.followed_artists: Set[Artist] = set()
        self.offline_downloads = OfflineDownloads(self)
    
    def create_playlist(self, name: str, is_public: bool = True) -> Playlist:
        """Create a new playlist"""
        playlist_id = f"PL-{len(self.playlists) + 1:04d}-{self.user_id}"
        playlist = Playlist(playlist_id, name, self, is_public)
        self.playlists.append(playlist)
        return playlist
    
    def play_song(self, song: Song, duration_played: int = None):
        """Play a song"""
        # Use full duration if not specified
        if duration_played is None:
            duration_played = song.duration
        
        # Record play
        song.play(self)
        self.listening_history.add_play(song, duration_played)
    
    def like_song(self, song: Song):
        """Like a song"""
        self.liked_songs.add(song)
        song.like(self)
    
    def unlike_song(self, song: Song):
        """Unlike a song"""
        if song in self.liked_songs:
            self.liked_songs.remove(song)
            song.unlike(self)
    
    def follow_artist(self, artist: Artist):
        """Follow an artist"""
        self.followed_artists.add(artist)
        artist.followers.add(self)
    
    def unfollow_artist(self, artist: Artist):
        """Unfollow an artist"""
        if artist in self.followed_artists:
            self.followed_artists.remove(artist)
            if self in artist.followers:
                artist.followers.remove(self)
    
    def get_recommendations(self, count: int = 10) -> List[Song]:
        """
        Get song recommendations based on listening history
        Algorithm: Recommend songs by artists user frequently listens to
        """
        # Count plays by artist
        artist_plays = defaultdict(int)
        for entry in self.listening_history.history:
            artist_plays[entry['song'].artist] += 1
        
        # Get top artists
        top_artists = sorted(artist_plays.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Get songs from top artists that user hasn't played much
        recommendations = []
        played_songs = {entry['song'] for entry in self.listening_history.history}
        
        for artist, _ in top_artists:
            for album in artist.albums_list:
                for song in album.songs_list:
                    if song not in played_songs and song not in recommendations:
                        recommendations.append(song)
                        if len(recommendations) >= count:
                            return recommendations
        
        return recommendations
    
    def generate_yearly_wrap_up(self, year: int = None) -> Dict:
        """
        Generate Spotify Wrapped-style yearly summary
        """
        if year is None:
            year = datetime.now().year
        
        # Get plays from the specified year
        start_date = datetime(year, 1, 1)
        end_date = datetime(year, 12, 31, 23, 59, 59)
        yearly_plays = self.listening_history.get_plays_in_period(start_date, end_date)
        
        if not yearly_plays:
            return {"message": f"No listening data for {year}"}
        
        # Calculate statistics
        songs_played = [entry['song'] for entry in yearly_plays]
        artists_played = [song.artist for song in songs_played]
        genres_played = [artist.genre for artist in artists_played]
        
        # Top songs
        song_counts = Counter(songs_played)
        top_songs = song_counts.most_common(5)
        
        # Top artists
        artist_counts = Counter(artists_played)
        top_artists = artist_counts.most_common(5)
        
        # Top genres
        genre_counts = Counter(genres_played)
        top_genres = genre_counts.most_common(5)
        
        # Total listening time
        total_time = sum(entry['duration_played'] for entry in yearly_plays)
        total_hours = total_time // 3600
        total_minutes = (total_time % 3600) // 60
        
        wrap_up = {
            'year': year,
            'total_plays': len(yearly_plays),
            'unique_songs': len(set(songs_played)),
            'unique_artists': len(set(artists_played)),
            'total_listening_time': f"{total_hours}h {total_minutes}m",
            'total_listening_seconds': total_time,
            'top_songs': [(song.title, song.artist.name, count) 
                         for song, count in top_songs],
            'top_artists': [(artist.name, count) for artist, count in top_artists],
            'top_genres': [(genre, count) for genre, count in top_genres]
        }
        
        return wrap_up
    
    def __repr__(self) -> str:
        return f"User({self.name}, {self.subscription_tier.value})"
    
    def __hash__(self):
        return hash(self.user_id)
    
    def __eq__(self, other):
        if isinstance(other, User):
            return self.user_id == other.user_id
        return False


# =============== DEMONSTRATION ===============

def main():
    """Demonstrate the Music Streaming Service"""
    
    print("=" * 70)
    print("🎵 MUSIC STREAMING SERVICE (SPOTIFY-LIKE SYSTEM) 🎵")
    print("=" * 70)
    
    # Create artists
    artist1 = Artist("ART001", "The Beatles", "Rock")
    artist2 = Artist("ART002", "Taylor Swift", "Pop")
    artist3 = Artist("ART003", "Ed Sheeran", "Pop")
    
    print(f"\n✓ Artists Created:")
    for artist in [artist1, artist2, artist3]:
        print(f"  {artist}")
    
    # Create albums (COMPOSITION: Album contains Songs)
    album1 = Album("ALB001", "Abbey Road", artist1, datetime(1969, 9, 26))
    album2 = Album("ALB002", "1989", artist2, datetime(2014, 10, 27))
    album3 = Album("ALB003", "Divide", artist3, datetime(2017, 3, 3))
    
    print(f"\n✓ Albums Created:")
    for album in [album1, album2, album3]:
        print(f"  {album}")
    
    # Create songs
    songs_beatles = [
        Song("S001", "Come Together", artist1, 259, album1),
        Song("S002", "Something", artist1, 182, album1),
        Song("S003", "Here Comes the Sun", artist1, 185, album1)
    ]
    for song in songs_beatles:
        album1.add_song(song)
    
    songs_taylor = [
        Song("S004", "Shake It Off", artist2, 219, album2),
        Song("S005", "Blank Space", artist2, 231, album2),
        Song("S006", "Style", artist2, 231, album2)
    ]
    for song in songs_taylor:
        album2.add_song(song)
    
    songs_ed = [
        Song("S007", "Shape of You", artist3, 233, album3),
        Song("S008", "Perfect", artist3, 263, album3),
        Song("S009", "Castle on the Hill", artist3, 261, album3)
    ]
    for song in songs_ed:
        album3.add_song(song)
    
    print(f"\n✓ Songs Added to Albums")
    print(f"  {album1.title}: {len(album1.songs_list)} songs, Total: {album1.get_total_duration_formatted()}")
    print(f"  {album2.title}: {len(album2.songs_list)} songs, Total: {album2.get_total_duration_formatted()}")
    print(f"  {album3.title}: {len(album3.songs_list)} songs, Total: {album3.get_total_duration_formatted()}")
    
    # Create users with different subscription tiers
    user1 = User("U001", "Alice", SubscriptionTier.PREMIUM)
    user2 = User("U002", "Bob", SubscriptionTier.FREE)
    user3 = User("U003", "Charlie", SubscriptionTier.STUDENT)
    
    print(f"\n✓ Users Created:")
    for user in [user1, user2, user3]:
        print(f"  {user}")
    
    # User follows artists
    user1.follow_artist(artist1)
    user1.follow_artist(artist2)
    user2.follow_artist(artist2)
    user2.follow_artist(artist3)
    
    print(f"\n✓ Artist Followers:")
    print(f"  {artist1.name}: {artist1.get_follower_count()} followers")
    print(f"  {artist2.name}: {artist2.get_follower_count()} followers")
    
    # Simulate listening
    print("\n" + "=" * 70)
    print("SIMULATING LISTENING ACTIVITY")
    print("=" * 70)
    
    # User1 listens to songs
    user1.play_song(songs_taylor[0])  # Shake It Off
    user1.play_song(songs_taylor[1])  # Blank Space
    user1.play_song(songs_ed[0])      # Shape of You
    user1.play_song(songs_taylor[0])  # Shake It Off again
    user1.play_song(songs_beatles[0]) # Come Together
    
    # User likes songs
    user1.like_song(songs_taylor[0])
    user1.like_song(songs_ed[0])
    
    print(f"\n✓ {user1.name} played {len(user1.listening_history.history)} songs")
    print(f"  Liked songs: {len(user1.liked_songs)}")
    print(f"  Total listening time: {user1.listening_history.get_total_listening_time() // 60} minutes")
    
    # Create playlists (COMPOSITION: Playlist contains Songs)
    print("\n" + "=" * 70)
    print("PLAYLIST MANAGEMENT")
    print("=" * 70)
    
    playlist1 = user1.create_playlist("My Favorites", is_public=True)
    
    # Add songs to playlist
    playlist1.add_song(songs_taylor[0], user1)
    playlist1.add_song(songs_taylor[1], user1)
    playlist1.add_song(songs_ed[0], user1)
    playlist1.add_song(songs_beatles[2], user1)
    
    print(f"\n✓ Playlist Created: {playlist1.name}")
    print(f"  Songs: {len(playlist1)}")
    print(f"  Duration: {playlist1.get_total_duration() // 60} minutes")
    
    # Collaborative playlist
    print("\n--- Collaborative Playlist ---")
    collab_playlist = user1.create_playlist("Road Trip Mix", is_public=True)
    collab_playlist.add_collaborator(user2)
    
    # Both users can add songs
    collab_playlist.add_song(songs_taylor[0], user1)
    collab_playlist.add_song(songs_ed[1], user2)  # Bob adds a song
    
    print(f"✓ Collaborative playlist created")
    print(f"  Creator: {collab_playlist.creator.name}")
    print(f"  Collaborators: {len(collab_playlist.collaborators)}")
    print(f"  Songs: {len(collab_playlist)}")
    
    # ITERATOR demonstration
    print("\n--- Iterating Through Playlist (using __iter__) ---")
    for i, song in enumerate(playlist1, 1):
        print(f"  {i}. {song.title} - {song.artist.name} ({song.get_duration_formatted()})")
    
    # SHUFFLE and REPEAT
    print("\n" + "=" * 70)
    print("PLAYBACK FEATURES (Shuffle & Repeat)")
    print("=" * 70)
    
    print(f"\nOriginal order:")
    for i, song in enumerate(playlist1):
        print(f"  {i+1}. {song.title}")
    
    # Enable shuffle
    playlist1.shuffle()
    print(f"\n✓ Shuffle enabled")
    print(f"Shuffled playback order:")
    for i in range(len(playlist1)):
        song = playlist1.get_current_song()
        if song:
            print(f"  {i+1}. {song.title}")
        playlist1.next_song()
    
    # Reset and try repeat mode
    playlist1.unshuffle()
    playlist1.set_repeat_mode(RepeatMode.ONE)
    print(f"\n✓ Repeat mode: {playlist1.repeat_mode.value}")
    
    # OFFLINE DOWNLOADS
    print("\n" + "=" * 70)
    print("OFFLINE DOWNLOADS")
    print("=" * 70)
    
    for user in [user1, user2, user3]:
        limit = user.offline_downloads.get_download_limit()
        print(f"\n{user.name} ({user.subscription_tier.value}):")
        print(f"  Download limit: {limit} songs")
        
        # Try to download songs
        if limit > 0:
            success = user.offline_downloads.download_song(songs_taylor[0])
            success2 = user.offline_downloads.download_song(songs_ed[0])
            downloaded = user.offline_downloads.get_download_count()
            available = user.offline_downloads.get_available_downloads()
            print(f"  Downloaded: {downloaded} songs")
            print(f"  Available: {available} remaining")
        else:
            print(f"  ✗ No offline downloads (Free tier)")
    
    # ROYALTY CALCULATIONS
    print("\n" + "=" * 70)
    print("ARTIST ROYALTY CALCULATIONS")
    print("=" * 70)
    
    # Simulate more plays
    for _ in range(100):
        user1.play_song(random.choice(songs_taylor))
        user2.play_song(random.choice(songs_ed))
        user3.play_song(random.choice(songs_beatles))
    
    print(f"\nRoyalties (at $0.004 per stream):")
    for artist in [artist1, artist2, artist3]:
        total_plays = artist.get_total_plays()
        royalties = artist.calculate_royalties()
        monthly_listeners = artist.get_monthly_listeners_count()
        print(f"\n{artist.name}:")
        print(f"  Total plays: {total_plays:,}")
        print(f"  Monthly listeners: {monthly_listeners}")
        print(f"  Royalties: ${royalties:,.2f}")
    
    # RECOMMENDATIONS
    print("\n" + "=" * 70)
    print("SONG RECOMMENDATIONS")
    print("=" * 70)
    
    recommendations = user1.get_recommendations(5)
    print(f"\n{user1.name}'s recommendations:")
    for i, song in enumerate(recommendations, 1):
        print(f"  {i}. {song.title} - {song.artist.name}")
    
    # YEARLY WRAP-UP
    print("\n" + "=" * 70)
    print("YEARLY WRAP-UP (Spotify Wrapped Style)")
    print("=" * 70)
    
    # Simulate more listening for wrap-up
    all_songs = songs_beatles + songs_taylor + songs_ed
    for _ in range(50):
        user1.play_song(random.choice(all_songs))
    
    wrap_up = user1.generate_yearly_wrap_up()
    
    print(f"\n🎉 {user1.name}'s {wrap_up['year']} Wrapped:")
    print(f"  Total plays: {wrap_up['total_plays']}")
    print(f"  Unique songs: {wrap_up['unique_songs']}")
    print(f"  Unique artists: {wrap_up['unique_artists']}")
    print(f"  Total listening time: {wrap_up['total_listening_time']}")
    
    print(f"\n  Top 5 Songs:")
    for title, artist_name, count in wrap_up['top_songs']:
        print(f"    • {title} by {artist_name} - {count} plays")
    
    print(f"\n  Top 5 Artists:")
    for artist_name, count in wrap_up['top_artists']:
        print(f"    • {artist_name} - {count} plays")
    
    print(f"\n  Top Genres:")
    for genre, count in wrap_up['top_genres']:
        print(f"    • {genre} - {count} plays")
    
    # Song statistics
    print("\n" + "=" * 70)
    print("SONG STATISTICS")
    print("=" * 70)
    
    print(f"\nMost played songs:")
    all_songs_sorted = sorted(all_songs, key=lambda s: s.play_count, reverse=True)
    for i, song in enumerate(all_songs_sorted[:5], 1):
        print(f"  {i}. {song.title} - {song.artist.name}")
        print(f"     Plays: {song.play_count}, Likes: {song.get_likes_count()}")
    
    print("\n" + "=" * 70)
    print("DEMONSTRATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()