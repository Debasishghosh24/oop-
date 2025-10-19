from datetime import datetime
from typing import List

# ============ COMMENT CLASS ============
class Comment:
    """Represents a comment on a post"""
    
    def __init__(self, text, author):
        # Store comment text
        self.text = text
        # Reference to the user who commented
        self.author = author
        # Timestamp when comment was created
        self.timestamp = datetime.now()
        # List to store replies to this comment
        self.replies = []
    
    def add_reply(self, reply_text, reply_author):
        """Add a reply to this comment"""
        # Create a new Comment object for the reply
        reply = Comment(reply_text, reply_author)
        # Add to replies list
        self.replies.append(reply)
        print(f"💬 {reply_author} replied to {self.author}'s comment")
        # Return self to allow method chaining
        return self
    
    def __str__(self):
        """Display comment nicely"""
        return f"@{self.author}: {self.text} ({self.timestamp.strftime('%H:%M')})"


# ============ POST CLASS ============
class Post:
    """Represents a social media post"""
    
    def __init__(self, content, author):
        # The text content of the post
        self.content = content
        # Reference to the user who created the post
        self.author = author
        # When the post was created
        self.timestamp = datetime.now()
        # Number of likes the post has
        self.likes = 0
        # List of comments on the post
        self.comments = []
        # Whether post has been shared
        self.is_shared = False
        # Track if user already liked (prevent double-liking)
        self.liked_by = set()
    
    def like(self, user=None):
        """Like the post - METHOD CHAINING"""
        # If user not provided, assume author liked their own post
        if user is None:
            user = self.author
        
        # Check if user already liked this post
        if user not in self.liked_by:
            # Increment like count
            self.likes += 1
            # Track that this user liked it
            self.liked_by.add(user)
            print(f"❤️ {user} liked the post")
        else:
            print(f"⚠️ {user} already liked this post")
        
        # Return self to allow chaining: post.like().comment()
        return self
    
    def comment(self, text, commenter):
        """Add a comment to the post - METHOD CHAINING"""
        # Create new Comment object
        new_comment = Comment(text, commenter)
        # Add to comments list
        self.comments.append(new_comment)
        print(f"💭 {commenter} commented: {text}")
        # Return self for chaining
        return self
    
    def share(self, sharer=None):
        """Share the post - METHOD CHAINING"""
        if sharer is None:
            sharer = self.author
        
        # Mark as shared
        self.is_shared = True
        print(f"🔄 {sharer} shared the post from {self.author}")
        # Return self for chaining
        return self
    
    def view_comments(self):
        """Display all comments on the post"""
        if not self.comments:
            print("No comments yet")
            return self
        
        print(f"\n--- Comments ({len(self.comments)}) ---")
        # Loop through each comment
        for i, comment in enumerate(self.comments, 1):
            print(f"{i}. {comment}")
            # Show replies if any exist
            if comment.replies:
                for reply in comment.replies:
                    print(f"   ↳ {reply}")
        return self
    
    def __str__(self):
        """Display post nicely"""
        return f"@{self.author}: {self.content}\n   ❤️ {self.likes} likes | 💬 {len(self.comments)} comments"


# ============ TIMELINE CLASS (Composition) ============
class Timeline:
    """Aggregates posts from followed users"""
    
    def __init__(self, user):
        # Reference to the user who owns this timeline
        self.user = user
        # List of posts from followed users
        self.posts = []
    
    def add_post(self, post):
        """Add a post to the timeline"""
        # Insert at beginning so newest posts appear first
        self.posts.insert(0, post)
        print(f"📱 Added post from {post.author} to {self.user}'s timeline")
    
    def display_timeline(self):
        """Show all posts in the timeline"""
        if not self.posts:
            print(f"No posts in {self.user}'s timeline")
            return
        
        print(f"\n{'='*50}")
        print(f"📰 {self.user}'s Timeline ({len(self.posts)} posts)")
        print(f"{'='*50}")
        # Loop through each post
        for post in self.posts:
            print(f"\n{post}")
            print(f"Posted at: {post.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")


# ============ USER CLASS ============
class User:
    """Represents a social media user"""
    
    def __init__(self, username, email):
        # Username unique identifier
        self.username = username
        # Email address
        self._email = email
        # Set of users this person follows (using set for fast lookup)
        self.following = set()
        # Set of users who follow this person
        self.followers = set()
        # List of posts created by this user
        self.posts = []
        # Timeline object containing posts from followed users (Composition)
        self.timeline = Timeline(self)
        # Privacy setting: whether profile is public or private
        self._is_private = False
    
    # ============ PROPERTY DECORATORS ============
    @property
    def email(self):
        """Get email address"""
        return self._email
    
    @email.setter
    def email(self, new_email):
        """Set email with validation"""
        # Simple email validation
        if "@" in new_email and "." in new_email:
            self._email = new_email
            print(f"✅ Email updated to {new_email}")
        else:
            print(f"❌ Invalid email format")
    
    @property
    def is_private(self):
        """Get privacy setting"""
        return self._is_private
    
    @is_private.setter
    def is_private(self, value):
        """Set privacy setting"""
        self._is_private = value
        status = "Private" if value else "Public"
        print(f"🔒 {self.username}'s profile is now {status}")
    
    # ============ FOLLOW/UNFOLLOW METHODS ============
    def follow(self, other_user):
        """Follow another user - bidirectional update"""
        # Check if already following
        if other_user in self.following:
            print(f"⚠️ {self.username} already follows {other_user.username}")
            return
        
        # Check privacy settings
        if other_user.is_private:
            print(f"🔒 {other_user.username}'s profile is private")
            return
        
        # Add to following set
        self.following.add(other_user)
        # Bidirectional update: add to their followers set
        other_user.followers.add(self)
        print(f"✅ {self.username} now follows {other_user.username}")
        
        # Add their recent posts to this user's timeline
        for post in other_user.posts:
            self.timeline.add_post(post)
    
    def unfollow(self, other_user):
        """Unfollow another user - bidirectional update"""
        # Check if actually following
        if other_user not in self.following:
            print(f"⚠️ {self.username} doesn't follow {other_user.username}")
            return
        
        # Remove from following set
        self.following.remove(other_user)
        # Bidirectional update: remove from their followers set
        other_user.followers.remove(self)
        print(f"❌ {self.username} unfollowed {other_user.username}")
    
    # ============ POST METHODS ============
    def create_post(self, content):
        """Create a new post"""
        # Create Post object with content and this user as author
        post = Post(content, self.username)
        # Add to user's posts list
        self.posts.append(post)
        print(f"📝 {self.username} created a post")
        
        # Add post to all followers' timelines
        for follower in self.followers:
            # Add post to each follower's timeline
            follower.timeline.add_post(post)
        
        # Return the post for method chaining
        return post
    
    # ============ DUNDER METHODS ============
    def __len__(self):
        """Return number of followers - called by len()"""
        # len(user) returns follower count
        return len(self.followers)
    
    def __contains__(self, other_user):
        """Check if following another user - called by 'in' operator"""
        # Check if other_user is in following set
        return other_user in self.following
    
    def __str__(self):
        """Display user information nicely"""
        return f"@{self.username} | Followers: {len(self.followers)} | Following: {len(self.following)}"
    
    # ============ DISPLAY METHODS ============
    def view_followers(self):
        """Show list of followers"""
        print(f"\n--- {self.username}'s Followers ({len(self.followers)}) ---")
        if not self.followers:
            print("No followers yet")
            return
        
        # Loop through followers set
        for follower in self.followers:
            print(f"  • @{follower.username}")
    
    def view_following(self):
        """Show list of users being followed"""
        print(f"\n--- {self.username} is Following ({len(self.following)}) ---")
        if not self.following:
            print("Not following anyone yet")
            return
        
        # Loop through following set
        for user in self.following:
            print(f"  • @{user.username}")
    
    def view_posts(self):
        """Show all posts created by this user"""
        print(f"\n--- {self.username}'s Posts ({len(self.posts)}) ---")
        if not self.posts:
            print("No posts yet")
            return
        
        # Loop through posts list
        for post in self.posts:
            print(f"\n{post}")
            print(f"Posted at: {post.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")


# ============ DEMO / TEST CODE ============
if __name__ == "__main__":
    print("=" * 60)
    print("📱 SOCIAL MEDIA PLATFORM DEMO")
    print("=" * 60)
    
    # Create users
    print("\n--- Creating Users ---")
    alice = User("alice", "alice@example.com")
    bob = User("bob", "bob@example.com")
    charlie = User("charlie", "charlie@example.com")
    
    # Display user info
    print(f"\n{alice}")
    print(f"{bob}")
    print(f"{charlie}")
    
    # Test following (bidirectional)
    print("\n--- Testing Follow (Bidirectional) ---")
    alice.follow(bob)
    bob.follow(charlie)
    
    # Test __len__() dunder method
    print("\n--- Testing __len__() for Followers ---")
    print(f"Bob has {len(bob)} follower(s)")  # This calls __len__()
    print(f"Charlie has {len(charlie)} follower(s)")
    
    # Test __contains__() dunder method
    print("\n--- Testing __contains__() (in operator) ---")
    print(f"Does Alice follow Bob? {bob in alice}")  # This calls __contains__()
    print(f"Does Alice follow Charlie? {charlie in alice}")
    
    # Test privacy settings (property decorators)
    print("\n--- Testing Privacy Settings ---")
    charlie.is_private = True
    alice.follow(charlie)  # Should fail because private
    
    # Create posts
    print("\n--- Creating Posts ---")
    post1 = bob.create_post("Just had an amazing lunch! 🍕")
    post2 = charlie.create_post("Coding all day 💻")
    
    # Test method chaining: post.like().comment().share()
    print("\n--- Testing Method Chaining ---")
    post1.like("alice").comment("Looks delicious!", "alice").share("alice")
    
    # More method chaining
    post2.like("bob").like("bob").comment("Nice code!", "bob")
    
    # View comments
    print("\n--- Viewing Comments ---")
    post1.view_comments()
    
    # Test replies
    print("\n--- Adding Replies to Comments ---")
    post1.comments[0].add_reply("Thanks!", "bob")
    post1.view_comments()
    
    # View timelines
    print("\n--- Viewing Timelines ---")
    alice.timeline.display_timeline()
    
    # Test email validation (property setter)
    print("\n--- Testing Email Property Setter ---")
    alice.email = "newemail@example.com"
    alice.email = "invalid-email"
    
    # View followers and following
    print("\n--- User Networks ---")
    alice.view_following()
    bob.view_followers()
    
    # Test unfollow
    print("\n--- Testing Unfollow ---")
    alice.unfollow(bob)
    print(f"Does Alice still follow Bob? {bob in alice}")