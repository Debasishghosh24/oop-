from datetime import datetime, timedelta
from enum import Enum
from typing import List, Optional
import random

# ============ ENUMS ============
class ContentRating(Enum):
    """Age ratings for content"""
    G = 0              # General Audiences (0+)
    PG = 7             # Parental Guidance (7+)
    PG_13 = 13         # PG-13 (13+)
    R = 17             # Restricted (17+)
    NC_17 = 18         # Adults Only (18+)

class VideoQuality(Enum):
    """Streaming quality options"""
    SD = "480p"        # Standard Definition
    HD = "720p"        # High Definition
    FULL_HD = "1080p"  # Full HD
    ULTRA_HD = "4K"    # Ultra HD

class SubscriptionTier(Enum):
    """Types of subscription plans"""
    BASIC = "Basic"
    STANDARD = "Standard"
    PREMIUM = "Premium"


# ============ CONTENT CLASS (Base Class) ============
class Content:
    """Base class for all streaming content"""
    
    # Class variable: tracks all content
    all_content = []
    # Class variable: total views across all content
    total_views = 0
    
    def __init__(self, title, genre, duration_minutes, rating, release_year):
        # Title of the content
        self.title = title
        # Genre (Comedy, Drama, Action, etc.)
        self.genre = genre
        # Duration in minutes
        self.duration_minutes = duration_minutes
        # Age rating (G, PG, R, etc.)
        self.rating = rating
        # Year it was released
        self.release_year = release_year
        # Number of times viewed
        self.view_count = 0
        # Average user rating (1-10)
        self.user_rating = 0
        # When content was added to platform
        self.added_date = datetime.now()
    
    def add_to_content_library(self):
        """Add content to the streaming library"""
        # Add to global content list
        Content.all_content.append(self)
        print(f"✅ '{self.title}' added to library")
    
    def calculate_watch_time(self):
        """Calculate total watch time - polymorphism (overridden in child classes)"""
        # Base class returns just the duration
        return self.duration_minutes
    
    def increment_view_count(self):
        """Increment view counter when content is watched"""
        # Add 1 to view count
        self.view_count += 1
        # Add to global total
        Content.total_views += 1
        print(f"👀 View count updated: {self.view_count}")
    
    @staticmethod
    def search(query, content_type=None, genre=None, rating=None):
        """Search for content with optional filters"""
        results = []
        
        # Loop through all content
        for content in Content.all_content:
            # Check if query matches title
            if query.lower() in content.title.lower():
                # Check content type filter
                if content_type and not isinstance(content, content_type):
                    continue  # Skip if doesn't match type
                
                # Check genre filter
                if genre and content.genre.lower() != genre.lower():
                    continue  # Skip if doesn't match genre
                
                # Check rating filter
                if rating and content.rating != rating:
                    continue  # Skip if doesn't match rating
                
                # All filters passed - add to results
                results.append(content)
        
        return results
    
    def __str__(self):
        """Display content info"""
        return f"{self.title} ({self.release_year}) | Genre: {self.genre} | Duration: {self.duration_minutes}m | Rating: {self.rating.name} | Views: {self.view_count}"


# ============ MOVIE CLASS ============
class Movie(Content):
    """Movies that can be watched"""
    
    def __init__(self, title, genre, duration_minutes, rating, release_year, 
                 director, cast_list, language, subtitles):
        # Call parent constructor
        super().__init__(title, genre, duration_minutes, rating, release_year)
        # Movie director
        self.director = director
        # List of actors
        self.cast_list = cast_list
        # Language (English, Spanish, etc.)
        self.language = language
        # List of available subtitle languages
        self.subtitles = subtitles
    
    def calculate_watch_time(self):
        """Calculate total watch time for movie"""
        # Polymorphism: Movie just returns its duration
        return self.duration_minutes
    
    def __str__(self):
        """Display movie information"""
        parent_str = super().__str__()
        return f"🎬 MOVIE: {parent_str} | Director: {self.director}"


# ============ TV SERIES CLASS ============
class TVSeries(Content):
    """TV series with multiple seasons and episodes"""
    
    def __init__(self, title, genre, episode_duration, rating, release_year,
                 seasons, episodes_per_season, episode_list):
        # Call parent constructor
        super().__init__(title, genre, episode_duration, rating, release_year)
        # Number of seasons
        self.seasons = seasons
        # Episodes per season (average)
        self.episodes_per_season = episodes_per_season
        # List of episode names
        self.episode_list = episode_list
    
    def calculate_watch_time(self):
        """Calculate total watch time for entire series"""
        # Polymorphism: TV Series calculates all episodes
        # Total time = episodes × episode duration
        total_episodes = self.seasons * self.episodes_per_season
        total_time = total_episodes * self.duration_minutes
        return total_time
    
    def get_episode_details(self, season, episode):
        """Get details about a specific episode"""
        # Calculate index in episode list
        index = (season - 1) * self.episodes_per_season + episode - 1
        
        # Check if valid episode
        if 0 <= index < len(self.episode_list):
            # Return episode name
            return self.episode_list[index]
        
        return None
    
    def __str__(self):
        """Display TV series information"""
        parent_str = super().__str__()
        return f"📺 TV SERIES: {parent_str} | Seasons: {self.seasons} | Episodes/Season: {self.episodes_per_season}"


# ============ DOCUMENTARY CLASS ============
class Documentary(Content):
    """Educational documentaries"""
    
    def __init__(self, title, genre, duration_minutes, rating, release_year,
                 topic, narrator, educational_rating):
        # Call parent constructor
        super().__init__(title, genre, duration_minutes, rating, release_year)
        # Topic of documentary (History, Nature, Science, etc.)
        self.topic = topic
        # Who narrates the documentary
        self.narrator = narrator
        # Educational rating (1-10)
        self.educational_rating = educational_rating
    
    def calculate_watch_time(self):
        """Calculate watch time for documentary"""
        # Polymorphism: Documentary returns its duration
        # Documentaries are usually shorter
        return self.duration_minutes
    
    def __str__(self):
        """Display documentary information"""
        parent_str = super().__str__()
        return f"🎓 DOCUMENTARY: {parent_str} | Topic: {self.topic} | Narrator: {self.narrator}"


# ============ STANDUP CLASS ============
class Standup(Content):
    """Stand-up comedy specials"""
    
    def __init__(self, title, genre, duration_minutes, rating, release_year,
                 comedian, venue, content_warning):
        # Call parent constructor
        super().__init__(title, genre, duration_minutes, rating, release_year)
        # Comedian's name
        self.comedian = comedian
        # Where it was filmed
        self.venue = venue
        # Content warnings (explicit language, adult themes, etc.)
        self.content_warning = content_warning
    
    def calculate_watch_time(self):
        """Calculate watch time for stand-up"""
        # Polymorphism: Stand-up returns its duration
        return self.duration_minutes
    
    def __str__(self):
        """Display standup information"""
        parent_str = super().__str__()
        return f"🎤 STANDUP: {parent_str} | Comedian: {self.comedian} | Venue: {self.venue}"


# ============ SUBSCRIPTION PLAN CLASS ============
class SubscriptionPlan:
    """Represents a subscription plan"""
    
    def __init__(self, plan_name, price_per_month, simultaneous_streams, max_video_quality):
        # Name of plan (Basic, Standard, Premium)
        self.plan_name = plan_name
        # Monthly cost in dollars
        self.price_per_month = price_per_month
        # How many people can watch at same time
        self.simultaneous_streams = simultaneous_streams
        # Maximum video quality allowed (480p, 720p, 1080p, 4K)
        self.max_video_quality = max_video_quality
    
    def __str__(self):
        """Display plan information"""
        return f"{self.plan_name}: ${self.price_per_month}/month | Streams: {self.simultaneous_streams} | Quality: {self.max_video_quality.value}"


# ============ VIEWING SESSION CLASS ============
class ViewingSession:
    """Tracks a user's watch progress on content"""
    
    def __init__(self, user, content):
        # User watching the content
        self.user = user
        # Content being watched
        self.content = content
        # Minutes watched so far
        self.minutes_watched = 0
        # When session started
        self.start_time = datetime.now()
        # Whether user is currently watching
        self.is_active = True
        # Last position where user stopped
        self.last_position = 0
    
    def update_progress(self, minutes_watched):
        """Update how much user has watched"""
        # Update minutes watched
        self.minutes_watched = minutes_watched
        # Update last position
        self.last_position = minutes_watched
        
        # Calculate percentage watched
        total_time = self.content.calculate_watch_time()
        percentage = (minutes_watched / total_time) * 100
        
        print(f"⏱️ Progress: {minutes_watched}/{total_time} minutes ({percentage:.1f}%) watched")
    
    def is_finished(self):
        """Check if content is fully watched"""
        # Get total duration
        total_time = self.content.calculate_watch_time()
        # Return True if watched 90% or more
        return self.minutes_watched >= (total_time * 0.9)
    
    def pause(self):
        """Pause the viewing session"""
        # Mark as inactive
        self.is_active = False
        # Save current position
        print(f"⏸️ Session paused at {self.minutes_watched} minutes")
    
    def resume(self):
        """Resume the viewing session"""
        # Mark as active again
        self.is_active = True
        print(f"▶️ Resuming from {self.last_position} minutes")
    
    def end_session(self):
        """End viewing session"""
        # Mark as inactive
        self.is_active = False
        
        # If watched more than 90%, mark as completed
        if self.is_finished():
            print(f"✅ {self.content.title} - COMPLETED")
            # Increment view count
            self.content.increment_view_count()
        else:
            print(f"⏹️ {self.content.title} - STOPPED at {self.minutes_watched} minutes")


# ============ USER CLASS ============
class User:
    """Represents a streaming platform user"""
    
    # Class variable: count all users
    total_users = 0
    
    def __init__(self, username, email, age, subscription_plan):
        # Username for login
        self.username = username
        # Email address
        self.email = email
        # Age (used for content restrictions)
        self.age = age
        # Subscription plan (Basic, Standard, Premium)
        self.subscription_plan = subscription_plan
        # Auto-generate user ID
        User.total_users += 1
        self.user_id = User.total_users
        # List of content watched (Composition)
        self.watch_history = []
        # List of saved content (Composition)
        self.watchlist = []
        # User preferences (favorite genres, etc.)
        self.preferences = {}
        # Active viewing sessions
        self.active_sessions = []
        # Viewed content (for recommendations)
        self.viewed_content = []
        
        print(f"✅ User '{username}' registered (ID: {self.user_id})")
    
    def can_watch(self, content):
        """Check if user's age allows viewing this content"""
        # Get content rating
        required_age = content.rating.value
        
        # Compare user age with requirement
        if self.age < required_age:
            print(f"❌ Cannot watch '{content.title}': Minimum age required: {required_age}, Your age: {self.age}")
            return False
        
        print(f"✅ Age check passed for '{content.title}'")
        return True
    
    def add_to_watchlist(self, content):
        """Add content to watchlist"""
        # Check if already in watchlist
        if content in self.watchlist:
            print(f"⚠️ '{content.title}' is already in your watchlist")
            return
        
        # Add to watchlist
        self.watchlist.append(content)
        print(f"📌 '{content.title}' added to watchlist")
    
    def remove_from_watchlist(self, content):
        """Remove content from watchlist"""
        # Check if in watchlist
        if content in self.watchlist:
            # Remove it
            self.watchlist.remove(content)
            print(f"📌 '{content.title}' removed from watchlist")
        else:
            print(f"⚠️ '{content.title}' is not in your watchlist")
    
    def start_watching(self, content):
        """Start watching content"""
        # Check age restriction
        if not self.can_watch(content):
            return None
        
        # Check simultaneous streams limit
        if len(self.active_sessions) >= self.subscription_plan.simultaneous_streams:
            print(f"❌ Cannot start new stream: Limit is {self.subscription_plan.simultaneous_streams}")
            return None
        
        # Create viewing session
        session = ViewingSession(self, content)
        # Add to active sessions
        self.active_sessions.append(session)
        
        print(f"▶️ Now watching: '{content.title}'")
        print(f"📺 Video quality: {self.subscription_plan.max_video_quality.value}")
        
        return session
    
    def continue_watching(self, content):
        """Continue watching content from where it was left off"""
        # Check if content in watch history
        if content in self.watch_history:
            # Find the session for this content
            for session in self.watch_history:
                if hasattr(session, 'content') and session.content == content:
                    print(f"▶️ Continuing '{content.title}' from {session.last_position} minutes")
                    return session
        
        # If not in history, start new session
        print(f"ℹ️ Starting new session for '{content.title}'")
        return self.start_watching(content)
    
    def get_recommendations(self):
        """Recommend content based on watch history"""
        # Get genres user has watched
        watched_genres = set()
        for session in self.watch_history:
            if hasattr(session, 'content'):
                watched_genres.add(session.content.genre)
        
        # If no watch history, recommend popular content
        if not watched_genres:
            print("ℹ️ Watch something first to get personalized recommendations!")
            recommendations = Content.all_content[:5]
        else:
            # Find content with matching genres
            recommendations = []
            for content in Content.all_content:
                # If user hasn't seen it and genre matches
                if content not in self.viewed_content and content.genre in watched_genres:
                    recommendations.append(content)
            
            # Limit to 5 recommendations
            recommendations = recommendations[:5]
        
        return recommendations
    
    def view_recommendations(self):
        """Display recommendations"""
        recommendations = self.get_recommendations()
        
        print(f"\n{'='*70}")
        print(f"🎬 PERSONALIZED RECOMMENDATIONS FOR {self.username}")
        print(f"{'='*70}")
        
        if not recommendations:
            print("No recommendations available")
        else:
            for i, content in enumerate(recommendations, 1):
                print(f"{i}. {content}")
        
        print(f"{'='*70}\n")
    
    def view_watchlist(self):
        """Display watchlist"""
        print(f"\n{'='*70}")
        print(f"📌 WATCHLIST FOR {self.username}")
        print(f"{'='*70}")
        
        if not self.watchlist:
            print("Your watchlist is empty")
        else:
            for i, content in enumerate(self.watchlist, 1):
                print(f"{i}. {content}")
        
        print(f"{'='*70}\n")
    
    def view_watch_history(self):
        """Display watch history"""
        print(f"\n{'='*70}")
        print(f"📺 WATCH HISTORY FOR {self.username}")
        print(f"{'='*70}")
        
        if not self.viewed_content:
            print("No watch history")
        else:
            for i, content in enumerate(self.viewed_content, 1):
                print(f"{i}. {content}")
        
        print(f"{'='*70}\n")
    
    def __str__(self):
        """Display user information"""
        return f"User: {self.username} (ID: {self.user_id}) | Plan: {self.subscription_plan.plan_name} | Age: {self.age}"


# ============ DEMO / TEST CODE ============
if __name__ == "__main__":
    print("=" * 70)
    print("🎬 STREAMING SERVICE PLATFORM DEMO")
    print("=" * 70)
    
    # Create subscription plans
    print("\n--- Creating Subscription Plans ---")
    basic = SubscriptionPlan("Basic", 9.99, 1, VideoQuality.SD)
    standard = SubscriptionPlan("Standard", 15.99, 2, VideoQuality.FULL_HD)
    premium = SubscriptionPlan("Premium", 19.99, 4, VideoQuality.ULTRA_HD)
    
    print(basic)
    print(standard)
    print(premium)
    
    # Create users
    print("\n--- Creating Users ---")
    user1 = User("john_doe", "john@email.com", 25, premium)
    user2 = User("jane_smith", "jane@email.com", 16, standard)
    user3 = User("bob_teen", "bob@email.com", 10, basic)
    
    print(user1)
    print(user2)
    print(user3)
    
    # Create content
    print("\n--- Creating Content ---")
    movie1 = Movie("Inception", "Sci-Fi", 148, ContentRating.PG_13, 2010,
                   "Christopher Nolan", ["Leonardo DiCaprio", "Ellen Page"], "English",
                   ["Spanish", "French", "German"])
    
    movie2 = Movie("The Godfather", "Crime", 175, ContentRating.R, 1972,
                   "Francis Ford Coppola", ["Marlon Brando", "Al Pacino"], "English",
                   ["Spanish", "Italian"])
    
    series1 = TVSeries("Breaking Bad", "Drama", 47, ContentRating.R, 2008,
                      seasons=5, episodes_per_season=10,
                      episode_list=["Pilot", "Cat's in the Bag", "And the Bag's in the River"] * 17)
    
    doc1 = Documentary("Planet Earth", "Nature", 58, ContentRating.G, 2016,
                      topic="Nature", narrator="David Attenborough", educational_rating=9)
    
    standup1 = Standup("Dave Chappelle: The Age of Spin", "Comedy", 65, ContentRating.R, 2017,
                      comedian="Dave Chappelle", venue="The Apollo Theater",
                      content_warning="Explicit Language")
    
    # Add content to library
    print("\n--- Adding Content to Library ---")
    movie1.add_to_content_library()
    movie2.add_to_content_library()
    series1.add_to_content_library()
    doc1.add_to_content_library()
    standup1.add_to_content_library()
    
    # Test polymorphism: calculate_watch_time()
    print("\n--- Testing Polymorphism (calculate_watch_time()) ---")
    print(f"Movie watch time: {movie1.calculate_watch_time()} minutes")
    print(f"TV Series watch time: {series1.calculate_watch_time()} minutes")
    print(f"Documentary watch time: {doc1.calculate_watch_time()} minutes")
    
    # Test age restrictions
    print("\n--- Testing Age Restrictions ---")
    user1.can_watch(movie1)  # 25 years old, PG-13 ✅
    user2.can_watch(movie1)  # 16 years old, PG-13 ✅
    user2.can_watch(movie2)  # 16 years old, R (17+) ❌
    user3.can_watch(doc1)    # 10 years old, G ✅
    
    # Test watchlist
    print("\n--- Testing Watchlist ---")
    user1.add_to_watchlist(movie1)
    user1.add_to_watchlist(series1)
    user1.view_watchlist()
    
    # Test watching content
    print("\n--- Testing Viewing Sessions ---")
    session1 = user1.start_watching(movie1)
    if session1:
        session1.update_progress(50)
        session1.pause()
        session1.resume()
        session1.update_progress(148)
        session1.end_session()
    
    # Test continue watching
    print("\n--- Testing Continue Watching ---")
    user1.viewed_content.append(movie1)
    user1.watch_history.append(session1)
    
    # Test search functionality
    print("\n--- Testing Search Functionality ---")
    results = Content.search("the", genre="Crime")
    print(f"Search results for 'the' in Crime genre:")
    for result in results:
        print(f"  • {result}")
    
    # Test recommendations
    print("\n--- Testing Recommendations ---")
    user1.viewed_content = [movie1, movie2]
    user1.view_recommendations()
    
    # Test simultaneous streams
    print("\n--- Testing Simultaneous Streams Limit ---")
    user2.start_watching(movie1)
    user2.start_watching(movie2)  # Should fail - limit is 2 but need room
    
    print(f"\nActive sessions for {user2.username}: {len(user2.active_sessions)}")