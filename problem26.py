from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from enum import Enum
from math import radians, cos, sin, asin, sqrt
import uuid

# Enums
class Gender(Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class SwipeType(Enum):
    PASS = "pass"
    LIKE = "like"
    SUPER_LIKE = "super_like"

class VerificationStatus(Enum):
    UNVERIFIED = "unverified"
    VERIFIED = "verified"
    SUSPENDED = "suspended"
    BANNED = "banned"

class ProfileStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    HIDDEN = "hidden"

class NotificationType(Enum):
    NEW_MATCH = "new_match"
    NEW_MESSAGE = "new_message"
    SUPER_LIKE = "super_like"
    PROFILE_VISIT = "profile_visit"

# Custom Exceptions
class DatingAppException(Exception):
    """Base exception for dating app"""
    pass

class ProfileVerificationException(DatingAppException):
    """Raised when profile verification fails"""
    pass

class MatchException(DatingAppException):
    """Raised when match operation fails"""
    pass

class Location:
    """Represents a geographic location"""
    
    def __init__(self, latitude: float, longitude: float, city: str = "", country: str = ""):
        self.latitude = latitude
        self.longitude = longitude
        self.city = city
        self.country = country
    
    def distance_to(self, other: 'Location') -> float:
        """Calculate distance in kilometers using Haversine formula"""
        try:
            lat1, lon1 = radians(self.latitude), radians(self.longitude)
            lat2, lon2 = radians(other.latitude), radians(other.longitude)
            
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            
            a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
            c = 2 * asin(sqrt(a))
            km = 6371 * c
            
            return km
        except:
            return 0.0
    
    def __repr__(self):
        return f"Location({self.city}, {self.country})"

class Message:
    """Represents a message in a conversation"""
    
    def __init__(self, message_id: str, sender: 'UserProfile', receiver: 'UserProfile',
                 content: str, timestamp: datetime = None):
        self.message_id = message_id
        self.sender = sender
        self.receiver = receiver
        self.content = content
        self.timestamp = timestamp or datetime.now()
        self.is_read = False
        self.read_at: Optional[datetime] = None
    
    def mark_as_read(self):
        """Mark message as read"""
        self.is_read = True
        self.read_at = datetime.now()
    
    def __repr__(self):
        status = "✓✓" if self.is_read else "✓"
        return (f"Message({self.sender.name} → {self.receiver.name}: "
                f"{self.content[:30]}... {status})")

class Like:
    """Represents a like/super_like action"""
    
    def __init__(self, liker: 'UserProfile', liked_user: 'UserProfile',
                 swipe_type: SwipeType = SwipeType.LIKE):
        self.like_id = str(uuid.uuid4())
        self.liker = liker
        self.liked_user = liked_user
        self.swipe_type = swipe_type
        self.timestamp = datetime.now()
        self.is_matched = False
    
    def __repr__(self):
        return (f"Like({self.liker.name} {self.swipe_type.value} "
                f"{self.liked_user.name})")

class Notification:
    """Represents a notification"""
    
    def __init__(self, recipient: 'UserProfile', notif_type: NotificationType,
                 title: str, content: str, related_user: Optional['UserProfile'] = None):
        self.notification_id = str(uuid.uuid4())
        self.recipient = recipient
        self.notif_type = notif_type
        self.title = title
        self.content = content
        self.related_user = related_user
        self.timestamp = datetime.now()
        self.is_read = False
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.is_read = True
    
    def __repr__(self):
        return f"Notification({self.recipient.name}: {self.title})"

class Preference:
    """Represents user's dating preferences"""
    
    def __init__(self, user_id: str, min_age: int = 18, max_age: int = 99,
                 distance_radius: float = 50.0, interested_in_gender: List[Gender] = None,
                 deal_breakers: List[str] = None):
        self.user_id = user_id
        self.min_age = min_age
        self.max_age = max_age
        self.distance_radius = distance_radius
        self.interested_in_gender = interested_in_gender or [Gender.FEMALE, Gender.MALE]
        self.deal_breakers = deal_breakers or []
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def matches_criteria(self, profile: 'UserProfile') -> bool:
        """Check if a profile matches the preferences"""
        if not (self.min_age <= profile.age <= self.max_age):
            return False
        
        if profile.gender not in self.interested_in_gender:
            return False
        
        profile_bio_lower = profile.bio.lower()
        for breaker in self.deal_breakers:
            if breaker.lower() in profile_bio_lower:
                return False
        
        return True
    
    def get_preference_summary(self) -> Dict:
        """Get preference summary"""
        return {
            'age_range': f"{self.min_age}-{self.max_age}",
            'interested_in': [g.value for g in self.interested_in_gender],
            'distance_radius_km': self.distance_radius,
            'deal_breakers': self.deal_breakers
        }
    
    def __repr__(self):
        return (f"Preference(Age: {self.min_age}-{self.max_age}, "
                f"Distance: {self.distance_radius}km)")

class Match:
    """Represents a match between two users"""
    
    def __init__(self, match_id: str, user1: 'UserProfile', user2: 'UserProfile',
                 match_date: datetime = None):
        self.match_id = match_id
        self.user1 = user1
        self.user2 = user2
        self.match_date = match_date or datetime.now()
        self.conversation: List[Message] = []
        self.is_active = True
        self.is_unmatched = False
        self.unmatched_by: Optional['UserProfile'] = None
        self.unmatched_at: Optional[datetime] = None
    
    def add_message(self, sender: 'UserProfile', content: str) -> Message:
        """Add a message to the conversation"""
        if sender not in [self.user1, self.user2]:
            raise MatchException(f"{sender.name} is not part of this match")
        
        receiver = self.user2 if sender == self.user1 else self.user1
        message = Message(str(uuid.uuid4()), sender, receiver, content)
        self.conversation.append(message)
        
        return message
    
    def get_conversation(self) -> List[Message]:
        """Get all messages in conversation"""
        return self.conversation
    
    def get_unread_messages(self, user: 'UserProfile') -> List[Message]:
        """Get unread messages for a user"""
        return [m for m in self.conversation 
                if m.receiver == user and not m.is_read]
    
    def get_other_user(self, user: 'UserProfile') -> 'UserProfile':
        """Get the other user in the match"""
        return self.user2 if user == self.user1 else self.user1
    
    def unmatch(self, user: 'UserProfile'):
        """Unmatch the connection"""
        if user not in [self.user1, self.user2]:
            raise MatchException("User is not part of this match")
        
        self.is_active = False
        self.is_unmatched = True
        self.unmatched_by = user
        self.unmatched_at = datetime.now()
        print(f"✓ {user.name} unmatched from {self.get_other_user(user).name}")
    
    @property
    def compatibility_score(self) -> float:
        """Calculate compatibility score (0-100)"""
        score = 0.0
        
        # Common interests (weight: 40%)
        common_interests = len(set(self.user1.interests) & set(self.user2.interests))
        total_interests = len(set(self.user1.interests) | set(self.user2.interests))
        interest_score = (common_interests / total_interests * 40) if total_interests > 0 else 0
        
        # Age difference (weight: 30%)
        age_diff = abs(self.user1.age - self.user2.age)
        age_score = max(0, 30 - (age_diff * 2))
        
        # Distance (weight: 20%)
        distance = self.user1.location.distance_to(self.user2.location)
        max_distance = 1000
        distance_score = max(0, 20 - (distance / max_distance * 20))
        
        # Profile verification (weight: 10%)
        verification_score = 10 if (self.user1.is_verified and self.user2.is_verified) else 5
        
        score = interest_score + age_score + distance_score + verification_score
        return min(100, max(0, score))
    
    def get_match_details(self) -> Dict:
        """Get detailed match information"""
        other_user = self.get_other_user(self.user1)
        return {
            'match_id': self.match_id,
            'matched_date': self.match_date.strftime('%Y-%m-%d %H:%M'),
            'compatibility_score': self.compatibility_score,
            'messages_count': len(self.conversation),
            'unread_messages': len(self.get_unread_messages(self.user1)),
            'is_active': self.is_active,
            'other_user': other_user.name
        }
    
    def __repr__(self):
        return (f"Match({self.user1.name} ♥ {self.user2.name}, "
                f"Score: {self.compatibility_score:.1f}%)")

class UserProfile:
    """Represents a user profile in the dating app"""
    
    def __init__(self, user_id: str, name: str, birthdate: datetime,
                 gender: Gender, bio: str, location: Location,
                 interests: List[str] = None, photos: List[str] = None):
        self.user_id = user_id
        self.name = name
        self.birthdate = birthdate
        self.gender = gender
        self.bio = bio
        self.location = location
        self.interests = interests or []
        self.photos = photos or []
        
        self.profile_status = ProfileStatus.ACTIVE
        self.verification_status = VerificationStatus.UNVERIFIED
        self.created_at = datetime.now()
        self.last_login = datetime.now()
        
        self.preferences = Preference(user_id)
        
        self.likes_given: List[Like] = []
        self.likes_received: List[Like] = []
        self.matches: List[Match] = []
        self.blocked_users: List['UserProfile'] = []
        self.reports: List[Dict] = []
        
        self.notifications: List[Notification] = []
    
    @property
    def age(self) -> int:
        """Calculate age from birthdate"""
        today = datetime.now()
        return today.year - self.birthdate.year - (
            (today.month, today.day) < (self.birthdate.month, self.birthdate.day)
        )
    
    @property
    def is_verified(self) -> bool:
        """Check if profile is verified"""
        return self.verification_status == VerificationStatus.VERIFIED
    
    @property
    def is_active(self) -> bool:
        """Check if profile is active (logged in within 24 hours)"""
        return (datetime.now() - self.last_login).days < 1
    
    @property
    def profile_completion(self) -> float:
        """Calculate profile completion percentage"""
        completion_items = [
            self.bio and len(self.bio) > 20,
            len(self.photos) >= 2,
            len(self.interests) >= 3,
            self.is_verified,
            self.preferences.deal_breakers
        ]
        return (sum(completion_items) / len(completion_items)) * 100
    
    def update_location(self, location: Location):
        """Update user location"""
        self.location = location
        print(f"✓ {self.name}'s location updated to {location}")
    
    def update_preferences(self, **kwargs):
        """Update user preferences"""
        for key, value in kwargs.items():
            if hasattr(self.preferences, key):
                setattr(self.preferences, key, value)
        print(f"✓ {self.name}'s preferences updated")
    
    def add_interest(self, interest: str):
        """Add an interest"""
        if interest not in self.interests:
            self.interests.append(interest)
            print(f"✓ Added interest '{interest}' to {self.name}")
    
    def remove_interest(self, interest: str):
        """Remove an interest"""
        if interest in self.interests:
            self.interests.remove(interest)
            print(f"✓ Removed interest '{interest}' from {self.name}")
    
    def add_photo(self, photo_url: str):
        """Add a photo"""
        if photo_url not in self.photos:
            self.photos.append(photo_url)
            print(f"✓ Added photo to {self.name}")
    
    def verify_profile(self) -> bool:
        """Verify profile"""
        if len(self.photos) >= 1 and len(self.bio) > 10:
            self.verification_status = VerificationStatus.VERIFIED
            print(f"✓ {self.name}'s profile verified ✓")
            return True
        print(f"✗ {self.name}'s profile verification failed")
        return False
    
    def block_user(self, user: 'UserProfile'):
        """Block a user"""
        if user not in self.blocked_users:
            self.blocked_users.append(user)
            print(f"✓ {user.name} blocked by {self.name}")
    
    def unblock_user(self, user: 'UserProfile'):
        """Unblock a user"""
        if user in self.blocked_users:
            self.blocked_users.remove(user)
            print(f"✓ {user.name} unblocked by {self.name}")
    
    def report_user(self, reported_user: 'UserProfile', reason: str):
        """Report a user"""
        report = {
            'report_id': str(uuid.uuid4()),
            'reported_user': reported_user.name,
            'reason': reason,
            'timestamp': datetime.now()
        }
        self.reports.append(report)
        print(f"✓ {reported_user.name} reported by {self.name} - Reason: {reason}")
    
    def update_last_login(self):
        """Update last login time"""
        self.last_login = datetime.now()
    
    def add_notification(self, notification: Notification):
        """Add a notification"""
        self.notifications.append(notification)
    
    def get_unread_notifications(self) -> List[Notification]:
        """Get unread notifications"""
        return [n for n in self.notifications if not n.is_read]
    
    def get_active_matches(self) -> List[Match]:
        """Get active matches"""
        return [m for m in self.matches if m.is_active]
    
    def get_profile_summary(self) -> Dict:
        """Get profile summary"""
        return {
            'user_id': self.user_id,
            'name': self.name,
            'age': self.age,
            'gender': self.gender.value,
            'location': str(self.location),
            'bio': self.bio,
            'interests': self.interests,
            'photos_count': len(self.photos),
            'verification_status': self.verification_status.value,
            'profile_status': self.profile_status.value,
            'is_active': self.is_active,
            'profile_completion': f"{self.profile_completion:.1f}%",
            'matches': len(self.get_active_matches()),
            'unread_notifications': len(self.get_unread_notifications())
        }
    
    def __repr__(self):
        status = "🟢" if self.is_active else "🔴"
        verified = "✓" if self.is_verified else "✗"
        return f"UserProfile({self.name}, {self.age}, {verified} {status})"

class DatingAppEngine:
    """Main engine for the dating app"""
    
    def __init__(self, app_name: str):
        self.app_name = app_name
        self.users: Dict[str, UserProfile] = {}
        self.matches: Dict[str, Match] = {}
        self.likes: List[Like] = []
    
    def register_user(self, name: str, birthdate: datetime, gender: Gender,
                     bio: str, location: Location, interests: List[str] = None) -> UserProfile:
        """Register a new user"""
        user_id = str(uuid.uuid4())
        user = UserProfile(user_id, name, birthdate, gender, bio, location, interests)
        self.users[user_id] = user
        print(f"✓ User '{name}' registered successfully")
        return user
    
    def find_matches(self, user: UserProfile, limit: int = 10) -> List[UserProfile]:
        """Find potential matches for a user"""
        potential_matches = []
        
        for other_user in self.users.values():
            if other_user == user:
                continue
            
            if any(m for m in user.matches if m.get_other_user(user) == other_user):
                continue
            
            if other_user in user.blocked_users:
                continue
            
            if not user.preferences.matches_criteria(other_user):
                continue
            
            distance = user.location.distance_to(other_user.location)
            if distance > user.preferences.distance_radius:
                continue
            
            potential_matches.append(other_user)
        
        return potential_matches[:limit]
    
    def swipe(self, user: UserProfile, target_user: UserProfile, 
              swipe_type: SwipeType) -> Optional[Match]:
        """Process a swipe action"""
        like = Like(user, target_user, swipe_type)
        user.likes_given.append(like)
        target_user.likes_received.append(like)
        
        print(f"✓ {user.name} {swipe_type.value}d {target_user.name}")
        
        if swipe_type == SwipeType.SUPER_LIKE:
            notification = Notification(
                target_user,
                NotificationType.SUPER_LIKE,
                f"You got a Super Like! 💕",
                f"{user.name} super liked your profile!",
                user
            )
            target_user.add_notification(notification)
        
        # Check for mutual like
        mutual_like = None
        for received_like in target_user.likes_given:
            if received_like.liker == target_user and received_like.liked_user == user:
                if received_like.swipe_type in [SwipeType.LIKE, SwipeType.SUPER_LIKE]:
                    mutual_like = received_like
                    break
        
        if mutual_like and swipe_type in [SwipeType.LIKE, SwipeType.SUPER_LIKE]:
            match = self.create_match(user, target_user)
            return match
        
        return None
    
    def create_match(self, user1: UserProfile, user2: UserProfile) -> Match:
        """Create a match between two users"""
        match_id = str(uuid.uuid4())
        match = Match(match_id, user1, user2)
        
        self.matches[match_id] = match
        user1.matches.append(match)
        user2.matches.append(match)
        
        notification1 = Notification(
            user1,
            NotificationType.NEW_MATCH,
            f"New Match! 💕",
            f"You matched with {user2.name}!",
            user2
        )
        user1.add_notification(notification1)
        
        notification2 = Notification(
            user2,
            NotificationType.NEW_MATCH,
            f"New Match! 💕",
            f"You matched with {user1.name}!",
            user1
        )
        user2.add_notification(notification2)
        
        print(f"✓ New Match! {user1.name} ♥ {user2.name} (Compatibility: {match.compatibility_score:.1f}%)")
        
        return match
    
    def send_message(self, match: Match, sender: UserProfile, content: str) -> Message:
        """Send a message in a match"""
        message = match.add_message(sender, content)
        
        receiver = match.get_other_user(sender)
        notification = Notification(
            receiver,
            NotificationType.NEW_MESSAGE,
            f"New message from {sender.name}",
            content[:50],
            sender
        )
        receiver.add_notification(notification)
        
        print(f"✓ Message sent: {sender.name} → {receiver.name}")
        return message
    
    def get_app_statistics(self) -> Dict:
        """Get app statistics"""
        total_matches = len(self.matches)
        total_messages = sum(len(m.conversation) for m in self.matches.values())
        active_users = sum(1 for u in self.users.values() if u.is_active)
        verified_users = sum(1 for u in self.users.values() if u.is_verified)
        
        return {
            'total_users': len(self.users),
            'active_users': active_users,
            'verified_users': verified_users,
            'total_matches': total_matches,
            'total_messages': total_messages,
            'total_likes': len(self.likes)
        }
    
    def generate_app_report(self) -> str:
        """Generate comprehensive app report"""
        stats = self.get_app_statistics()
        report = []
        
        report.append("=" * 80)
        report.append(f"DATING APP REPORT - {self.app_name}")
        report.append("=" * 80)
        report.append(f"Total Users: {stats['total_users']}")
        report.append(f"Active Users: {stats['active_users']}")
        report.append(f"Verified Users: {stats['verified_users']}")
        report.append(f"Total Matches: {stats['total_matches']}")
        report.append(f"Total Messages: {stats['total_messages']}")
        report.append(f"Total Likes: {stats['total_likes']}")
        
        report.append("\n" + "-" * 80)
        report.append("TOP ACTIVE USERS")
        report.append("-" * 80)
        report.append(f"{'Rank':<6} {'Name':<20} {'Age':<6} {'Matches':<10} {'Status':<15}")
        report.append("-" * 80)
        
        sorted_users = sorted(self.users.values(), 
                            key=lambda u: len(u.get_active_matches()), reverse=True)
        for rank, user in enumerate(sorted_users[:10], 1):
            status = "🟢 Active" if user.is_active else "🔴 Inactive"
            report.append(
                f"{rank:<6} {user.name:<20} {user.age:<6} "
                f"{len(user.get_active_matches()):<10} {status:<15}"
            )
        
        report.append("\n" + "-" * 80)
        report.append("RECENT MATCHES")
        report.append("-" * 80)
        report.append(f"{'User 1':<20} {'User 2':<20} {'Score':<10} {'Messages':<10}")
        report.append("-" * 80)
        
        sorted_matches = sorted(self.matches.values(), 
                              key=lambda m: m.match_date, reverse=True)
        for match in sorted_matches[:10]:
            report.append(
                f"{match.user1.name:<20} {match.user2.name:<20} "
                f"{match.compatibility_score:<10.1f} {len(match.conversation):<10}"
            )
        
        report.append("=" * 80)
        return "\n".join(report)


# Demo Usage
if __name__ == "__main__":
    print("=" * 80)
    print("DATING APP BACKEND - Tinder-like Matching System")
    print("=" * 80)
    
    # Initialize app
    app = DatingAppEngine("LoveConnect")
    
    # Create users
    print("\n" + "=" * 80)
    print("REGISTERING USERS")
    print("=" * 80)
    
    alice = app.register_user(
        "Alice", 
        datetime(1995, 5, 15),
        Gender.FEMALE,
        "Love traveling, hiking, and reading books. Seeking genuine connections!",
        Location(40.7128, -74.0060, "New York", "USA"),
        ["traveling", "hiking", "reading", "yoga"]
    )
    
    bob = app.register_user(
        "Bob",
        datetime(1993, 8, 20),
        Gender.MALE,
        "Passionate about technology and outdoor adventures. Coffee enthusiast!",
        Location(40.7580, -73.9855, "New York", "USA"),
        ["technology", "hiking", "coffee", "photography"]
    )
    
    charlie = app.register_user(
        "Charlie",
        datetime(1996, 3, 10),
        Gender.MALE,
        "Artist and musician. Looking for someone who appreciates creativity.",
        Location(34.0522, -118.2437, "Los Angeles", "USA"),
        ["art", "music", "movies", "coffee"]
    )
    
    diana = app.register_user(
        "Diana",
        datetime(1994, 11, 25),
        Gender.FEMALE,
        "Fitness enthusiast and foodie. Love trying new restaurants!",
        Location(40.7128, -74.0060, "New York", "USA"),
        ["fitness", "food", "travel", "movies"]
    )
    
    # Add photos and verify profiles
    print("\n" + "=" * 80)
    print("SETTING UP PROFILES")
    print("=" * 80)
    
    for user in [alice, bob, charlie, diana]:
        user.add_photo(f"photo_{user.name.lower()}_1.jpg")
        user.add_photo(f"photo_{user.name.lower()}_2.jpg")
        user.verify_profile()
    
    # Set preferences
    print("\n" + "=" * 80)
    print("SETTING USER PREFERENCES")
    print("=" * 80)
    
    alice.update_preferences(min_age=25, max_age=35, distance_radius=15)
    bob.update_preferences(min_age=24, max_age=32, distance_radius=15, interested_in_gender=[Gender.FEMALE])
    diana.update_preferences(min_age=26, max_age=36, distance_radius=15, interested_in_gender=[Gender.MALE])
    
    # Find matches
    print("\n" + "=" * 80)
    print("FINDING POTENTIAL MATCHES")
    print("=" * 80)
    
    alice_matches = app.find_matches(alice)
    print(f"\nPotential matches for {alice.name}: {[u.name for u in alice_matches]}")
    
    # Swiping
    print("\n" + "=" * 80)
    print("SWIPING")
    print("=" * 80)
    
    # Bob likes Alice
    app.swipe(bob, alice, SwipeType.LIKE)
    
    # Alice likes Bob back (mutual match!)
    app.swipe(alice, bob, SwipeType.LIKE)
    
    # Bob super likes Diana
    app.swipe(bob, diana, SwipeType.SUPER_LIKE)
    
    # Diana likes Bob back
    app.swipe(diana, bob, SwipeType.LIKE)
    
    # Alice likes Charlie
    app.swipe(alice, charlie, SwipeType.LIKE)
    
    # Messaging
    print("\n" + "=" * 80)
    print("MESSAGING")
    print("=" * 80)
    
    # Get Alice and Bob's match
    alice_bob_match = [m for m in alice.get_active_matches() if bob in [m.user1, m.user2]][0]
    
    app.send_message(alice_bob_match, bob, "Hey Alice! How's your day going? 😊")
    app.send_message(alice_bob_match, alice, "Hi Bob! Pretty good, just finished a hike! You? 🏔️")
    app.send_message(alice_bob_match, bob, "That's awesome! I love hiking too. Want to check out that trail upstate?")
    app.send_message(alice_bob_match, alice, "Absolutely! When are you free?")
    
    # Mark messages as read
    for msg in alice_bob_match.conversation:
        msg.mark_as_read()
    
    # Profile summaries
    print("\n" + "=" * 80)
    print("USER PROFILE SUMMARIES")
    print("=" * 80)
    
    for user in [alice, bob, charlie, diana]:
        summary = user.get_profile_summary()
        print(f"\n{user.name}'s Profile:")
        for key, value in summary.items():
            print(f"  {key}: {value}")
    
    # Block and report functionality
    print("\n" + "=" * 80)
    print("BLOCK & REPORT FUNCTIONALITY")
    print("=" * 80)
    
    alice.block_user(charlie)
    diana.report_user(charlie, "Inappropriate behavior")