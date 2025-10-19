from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from enum import Enum
import uuid

# Enums for auction status and bid type
class AuctionStatus(Enum):
    ACTIVE = "active"
    ENDED = "ended"
    CANCELLED = "cancelled"
    PENDING = "pending"

class BidType(Enum):
    MANUAL = "manual"
    PROXY = "proxy"
    AUTOMATIC = "automatic"

# Custom Exceptions
class AuctionException(Exception):
    """Base exception for auction system"""
    pass

class AuctionNotActiveError(AuctionException):
    """Raised when trying to bid on inactive auction"""
    pass

class InvalidBidError(AuctionException):
    """Raised when bid amount is invalid"""
    pass

class AuctionEndedError(AuctionException):
    """Raised when trying to modify ended auction"""
    pass

class User:
    """Represents a user in the auction system"""
    
    def __init__(self, user_id: str, username: str, email: str, reputation: int = 0):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.reputation = reputation
        self.bid_history: List['Bid'] = []
        self.seller_items: List['AuctionItem'] = []
        self.won_items: List['AuctionItem'] = []
        self.total_spent = 0.0
        self.total_earned = 0.0
    
    def add_reputation(self, points: int):
        """Add reputation points"""
        self.reputation += points
        print(f"✓ {self.username} reputation increased by {points} (Total: {self.reputation})")
    
    def remove_reputation(self, points: int):
        """Remove reputation points"""
        self.reputation = max(0, self.reputation - points)
        print(f"✗ {self.username} reputation decreased by {points} (Total: {self.reputation})")
    
    def __repr__(self):
        return f"User({self.username}, Reputation: {self.reputation})"

class Bid:
    """Represents a bid in an auction"""
    
    def __init__(self, bid_id: str, bidder: User, amount: float, 
                 timestamp: datetime, bid_type: BidType = BidType.MANUAL):
        self.bid_id = bid_id
        self.bidder = bidder
        self.amount = amount
        self.timestamp = timestamp
        self.bid_type = bid_type
        self.is_winning = False
    
    def __repr__(self):
        return (f"Bid({self.bidder.username}: ${self.amount:.2f} - "
                f"{self.bid_type.value} - {self.timestamp.strftime('%Y-%m-%d %H:%M')})")

class AuctionItem:
    """Represents an auction item"""
    
    def __init__(self, item_id: str, title: str, description: str, 
                 seller: User, starting_price: float, end_time: datetime,
                 reserve_price: Optional[float] = None, quantity: int = 1):
        self.item_id = item_id
        self.title = title
        self.description = description
        self.seller = seller
        self.starting_price = starting_price
        self.current_bid = starting_price
        self.current_highest_bidder: Optional[User] = None
        self.end_time = end_time
        self.reserve_price = reserve_price or starting_price
        self.quantity = quantity
        self.bids: List[Bid] = []
        self.status = AuctionStatus.PENDING
        self.created_at = datetime.now()
        self.ended_at: Optional[datetime] = None
        self.watchers: List[User] = []
        
        # Add to seller's items
        seller.seller_items.append(self)
    
    def is_active(self) -> bool:
        """Check if auction is currently active"""
        return (self.status == AuctionStatus.ACTIVE and 
                datetime.now() < self.end_time)
    
    def is_ended(self) -> bool:
        """Check if auction has ended"""
        return datetime.now() >= self.end_time or self.status == AuctionStatus.ENDED
    
    def get_time_remaining(self) -> timedelta:
        """Get time remaining for auction"""
        if self.is_ended():
            return timedelta(0)
        return self.end_time - datetime.now()
    
    def get_hours_remaining(self) -> float:
        """Get hours remaining as float"""
        remaining = self.get_time_remaining()
        return remaining.total_seconds() / 3600
    
    def add_watcher(self, user: User):
        """Add user to watchers list"""
        if user not in self.watchers:
            self.watchers.append(user)
            print(f"✓ {user.username} is now watching '{self.title}'")
    
    def remove_watcher(self, user: User):
        """Remove user from watchers list"""
        if user in self.watchers:
            self.watchers.remove(user)
            print(f"✓ {user.username} stopped watching '{self.title}'")
    
    def place_bid(self, bidder: User, amount: float, 
                  bid_type: BidType = BidType.MANUAL) -> Bid:
        """Place a bid on the item"""
        # Validate auction status
        if not self.is_active():
            raise AuctionNotActiveError(
                f"Auction '{self.title}' is not active. Status: {self.status.value}")
        
        # Seller cannot bid on own auction
        if bidder == self.seller:
            raise InvalidBidError("Seller cannot bid on their own auction")
        
        # Bid must be higher than current bid
        if amount <= self.current_bid:
            raise InvalidBidError(
                f"Bid amount (${amount:.2f}) must be higher than current bid (${self.current_bid:.2f})")
        
        # Create new bid
        bid = Bid(
            bid_id=str(uuid.uuid4()),
            bidder=bidder,
            amount=amount,
            timestamp=datetime.now(),
            bid_type=bid_type
        )
        
        # Update previous winning bid
        if self.current_highest_bidder:
            for prev_bid in self.bids:
                if prev_bid.bidder == self.current_highest_bidder and prev_bid.is_winning:
                    prev_bid.is_winning = False
                    break
        
        # Set new winning bid
        bid.is_winning = True
        self.bids.append(bid)
        self.current_bid = amount
        self.current_highest_bidder = bidder
        bidder.bid_history.append(bid)
        
        print(f"✓ {bidder.username} placed a bid of ${amount:.2f} on '{self.title}'")
        
        # Notify watchers
        self._notify_watchers(f"New bid: ${amount:.2f} on '{self.title}'")
        
        return bid
    
    def place_proxy_bid(self, bidder: User, max_bid: float) -> Bid:
        """Place automatic proxy bid that increments automatically"""
        if not self.is_active():
            raise AuctionNotActiveError(f"Auction is not active")
        
        if bidder == self.seller:
            raise InvalidBidError("Seller cannot bid on their own auction")
        
        # Minimum increment (1% of current bid or $1, whichever is greater)
        increment = max(1.0, self.current_bid * 0.01)
        next_bid = min(max_bid, self.current_bid + increment)
        
        return self.place_bid(bidder, next_bid, BidType.PROXY)
    
    def _notify_watchers(self, message: str):
        """Notify all watchers of auction updates"""
        for watcher in self.watchers:
            if watcher != self.current_highest_bidder:
                pass  # In real system, send notification
    
    def end_auction(self) -> Optional[Tuple[User, float]]:
        """End the auction and determine winner"""
        if self.status == AuctionStatus.ENDED:
            raise AuctionEndedError("Auction has already ended")
        
        self.status = AuctionStatus.ENDED
        self.ended_at = datetime.now()
        
        # Check if reserve price was met
        if self.current_bid < self.reserve_price:
            print(f"✗ Auction '{self.title}' ended - Reserve price not met "
                  f"(Current: ${self.current_bid:.2f}, Reserve: ${self.reserve_price:.2f})")
            return None
        
        # Award to highest bidder
        if self.current_highest_bidder:
            winner = self.current_highest_bidder
            winning_price = self.current_bid
            
            # Update statistics
            winner.won_items.append(self)
            winner.total_spent += winning_price
            self.seller.total_earned += winning_price
            
            # Update reputation
            winner.add_reputation(1)
            self.seller.add_reputation(1)
            
            print(f"✓ Auction '{self.title}' ended - Winner: {winner.username} "
                  f"for ${winning_price:.2f}")
            
            return (winner, winning_price)
        
        print(f"✗ Auction '{self.title}' ended - No bids received")
        return None
    
    def cancel_auction(self, reason: str = ""):
        """Cancel the auction"""
        if self.status == AuctionStatus.ENDED:
            raise AuctionEndedError("Cannot cancel an ended auction")
        
        self.status = AuctionStatus.CANCELLED
        print(f"✗ Auction '{self.title}' cancelled. {reason}")
    
    def get_bid_history(self) -> List[Bid]:
        """Get all bids sorted by amount descending"""
        return sorted(self.bids, key=lambda b: b.amount, reverse=True)
    
    def get_auction_summary(self) -> Dict:
        """Get comprehensive auction summary"""
        return {
            'item_id': self.item_id,
            'title': self.title,
            'seller': self.seller.username,
            'status': self.status.value,
            'starting_price': self.starting_price,
            'reserve_price': self.reserve_price,
            'current_bid': self.current_bid,
            'highest_bidder': self.current_highest_bidder.username if self.current_highest_bidder else "None",
            'number_of_bids': len(self.bids),
            'watchers': len(self.watchers),
            'time_remaining': str(self.get_time_remaining()).split('.')[0] if not self.is_ended() else "Ended",
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'ended_at': self.ended_at.strftime('%Y-%m-%d %H:%M:%S') if self.ended_at else "N/A"
        }
    
    def __repr__(self):
        return (f"AuctionItem({self.title}, Current Bid: ${self.current_bid:.2f}, "
                f"Status: {self.status.value})")


class AuctionPlatform:
    """Main auction platform managing multiple auctions"""
    
    def __init__(self, platform_name: str):
        self.platform_name = platform_name
        self.users: Dict[str, User] = {}
        self.auction_items: Dict[str, AuctionItem] = {}
        self.completed_auctions: List[AuctionItem] = []
    
    def register_user(self, username: str, email: str) -> User:
        """Register a new user"""
        user_id = str(uuid.uuid4())
        user = User(user_id, username, email)
        self.users[user_id] = user
        print(f"✓ User '{username}' registered successfully")
        return user
    
    def create_auction(self, title: str, description: str, seller: User,
                      starting_price: float, duration_hours: int,
                      reserve_price: Optional[float] = None) -> AuctionItem:
        """Create a new auction item"""
        item_id = str(uuid.uuid4())
        end_time = datetime.now() + timedelta(hours=duration_hours)
        
        auction = AuctionItem(
            item_id=item_id,
            title=title,
            description=description,
            seller=seller,
            starting_price=starting_price,
            end_time=end_time,
            reserve_price=reserve_price
        )
        
        auction.status = AuctionStatus.ACTIVE
        self.auction_items[item_id] = auction
        print(f"✓ Auction created: '{title}' by {seller.username}")
        return auction
    
    def get_active_auctions(self) -> List[AuctionItem]:
        """Get all active auctions"""
        return [a for a in self.auction_items.values() if a.is_active()]
    
    def get_auction_by_id(self, item_id: str) -> Optional[AuctionItem]:
        """Get auction by item ID"""
        return self.auction_items.get(item_id)
    
    def search_auctions(self, keyword: str) -> List[AuctionItem]:
        """Search auctions by title or description"""
        keyword_lower = keyword.lower()
        results = []
        
        for auction in self.auction_items.values():
            if (keyword_lower in auction.title.lower() or 
                keyword_lower in auction.description.lower()):
                results.append(auction)
        
        return results
    
    def process_ended_auctions(self):
        """Check and process all ended auctions"""
        print("\n" + "=" * 80)
        print("PROCESSING ENDED AUCTIONS")
        print("=" * 80)
        
        for auction in list(self.auction_items.values()):
            if auction.is_ended() and auction.status != AuctionStatus.ENDED:
                result = auction.end_auction()
                if result:
                    self.completed_auctions.append(auction)
    
    def get_platform_statistics(self) -> Dict:
        """Get platform-wide statistics"""
        total_revenue = sum(a.current_bid for a in self.completed_auctions 
                          if a.status == AuctionStatus.ENDED and a.current_highest_bidder)
        
        return {
            'platform_name': self.platform_name,
            'total_users': len(self.users),
            'total_listings': len(self.auction_items),
            'active_auctions': len(self.get_active_auctions()),
            'completed_auctions': len(self.completed_auctions),
            'total_revenue': total_revenue,
            'avg_auction_value': total_revenue / len(self.completed_auctions) if self.completed_auctions else 0
        }
    
    def get_user_statistics(self, user: User) -> Dict:
        """Get user statistics"""
        selling_items = len(user.seller_items)
        sold_items = sum(1 for item in user.seller_items if item.status == AuctionStatus.ENDED)
        
        return {
            'username': user.username,
            'email': user.email,
            'reputation': user.reputation,
            'items_listed': selling_items,
            'items_sold': sold_items,
            'items_won': len(user.won_items),
            'total_spent': user.total_spent,
            'total_earned': user.total_earned,
            'number_of_bids': len(user.bid_history)
        }
    
    def generate_auction_report(self, auction: AuctionItem) -> str:
        """Generate detailed auction report"""
        report = []
        summary = auction.get_auction_summary()
        
        report.append("=" * 80)
        report.append("AUCTION DETAILS REPORT")
        report.append("=" * 80)
        
        for key, value in summary.items():
            report.append(f"{key.replace('_', ' ').title():<20}: {value}")
        
        report.append("\n" + "-" * 80)
        report.append("BID HISTORY")
        report.append("-" * 80)
        report.append(f"{'Rank':<6} {'Bidder':<20} {'Amount':<15} {'Type':<12} {'Time':<15}")
        report.append("-" * 80)
        
        bid_history = auction.get_bid_history()
        for rank, bid in enumerate(bid_history, 1):
            report.append(
                f"{rank:<6} {bid.bidder.username:<20} ${bid.amount:<14.2f} "
                f"{bid.bid_type.value:<12} {bid.timestamp.strftime('%H:%M:%S'):<15}"
            )
        
        report.append("=" * 80)
        return "\n".join(report)
    
    def generate_platform_report(self) -> str:
        """Generate comprehensive platform report"""
        report = []
        stats = self.get_platform_statistics()
        
        report.append("=" * 80)
        report.append(f"PLATFORM REPORT: {self.platform_name}")
        report.append("=" * 80)
        report.append(f"Total Users: {stats['total_users']}")
        report.append(f"Total Listings: {stats['total_listings']}")
        report.append(f"Active Auctions: {stats['active_auctions']}")
        report.append(f"Completed Auctions: {stats['completed_auctions']}")
        report.append(f"Total Revenue: ${stats['total_revenue']:,.2f}")
        report.append(f"Average Auction Value: ${stats['avg_auction_value']:,.2f}")
        
        report.append("\n" + "-" * 80)
        report.append("TOP SELLERS (BY REPUTATION)")
        report.append("-" * 80)
        report.append(f"{'Rank':<6} {'Username':<20} {'Reputation':<15} {'Items Sold':<15}")
        report.append("-" * 80)
        
        sorted_users = sorted(self.users.values(), key=lambda u: u.reputation, reverse=True)
        for rank, user in enumerate(sorted_users[:10], 1):
            sold_count = sum(1 for item in user.seller_items if item.status == AuctionStatus.ENDED)
            report.append(
                f"{rank:<6} {user.username:<20} {user.reputation:<15} {sold_count:<15}"
            )
        
        report.append("\n" + "-" * 80)
        report.append("ACTIVE AUCTIONS")
        report.append("-" * 80)
        report.append(f"{'Title':<35} {'Current Bid':<15} {'Time Left':<15}")
        report.append("-" * 80)
        
        active = self.get_active_auctions()
        for auction in active:
            title = auction.title[:32] + "..." if len(auction.title) > 32 else auction.title
            hours_left = auction.get_hours_remaining()
            report.append(
                f"{title:<35} ${auction.current_bid:<14.2f} {hours_left:<14.1f}h"
            )
        
        report.append("=" * 80)
        return "\n".join(report)


# Demo Usage
if __name__ == "__main__":
    print("=" * 80)
    print("ONLINE AUCTION SYSTEM - eBay-like Platform")
    print("=" * 80)
    
    # Create platform
    platform = AuctionPlatform("AuctionHub")
    
    # Register users
    print("\n" + "=" * 80)
    print("REGISTERING USERS")
    print("=" * 80)
    
    alice = platform.register_user("alice_seller", "alice@email.com")
    bob = platform.register_user("bob_buyer", "bob@email.com")
    charlie = platform.register_user("charlie_bidder", "charlie@email.com")
    diana = platform.register_user("diana_collector", "diana@email.com")
    
    # Create auctions
    print("\n" + "=" * 80)
    print("CREATING AUCTIONS")
    print("=" * 80)
    
    auction1 = platform.create_auction(
        title="Vintage iPhone 12 - Like New",
        description="Excellent condition, minimal use, all original accessories",
        seller=alice,
        starting_price=200.0,
        duration_hours=2,
        reserve_price=180.0
    )
    
    auction2 = platform.create_auction(
        title="MacBook Pro 16-inch M1",
        description="High performance laptop, perfect for developers",
        seller=alice,
        starting_price=800.0,
        duration_hours=3,
        reserve_price=750.0
    )
    
    auction3 = platform.create_auction(
        title="Vintage Camera Collection",
        description="3 classic film cameras from 1970s",
        seller=charlie,
        starting_price=150.0,
        duration_hours=4,
        reserve_price=200.0  # Reserve higher than starting price
    )
    
    # Add watchers
    print("\n" + "=" * 80)
    print("ADDING WATCHERS")
    print("=" * 80)
    
    auction1.add_watcher(bob)
    auction1.add_watcher(diana)
    auction2.add_watcher(bob)
    auction2.add_watcher(diana)
    auction3.add_watcher(bob)
    
    # Place bids
    print("\n" + "=" * 80)
    print("PLACING BIDS")
    print("=" * 80)
    
    try:
        # Auction 1: iPhone
        auction1.place_bid(bob, 250.0)
        auction1.place_bid(diana, 280.0)
        auction1.place_bid(bob, 300.0)
        auction1.place_bid(diana, 320.0)
        
        # Auction 2: MacBook
        auction2.place_bid(bob, 900.0)
        auction2.place_bid(diana, 950.0)
        auction2.place_bid(bob, 1000.0)
        
        # Auction 3: Cameras (will not meet reserve)
        auction3.place_bid(bob, 160.0)
        auction3.place_bid(diana, 180.0)
        
        # Try invalid bid
        print("\n" + "-" * 80)
        print("ATTEMPTING INVALID BID")
        print("-" * 80)
        auction1.place_bid(bob, 310.0)  # Should fail - lower than current
    
    except InvalidBidError as e:
        print(f"❌ Error: {e}")
    
    # Display auction reports before ending
    print("\n" + platform.generate_auction_report(auction1))
    print("\n" + platform.generate_auction_report(auction2))
    print("\n" + platform.generate_auction_report(auction3))
    
    # Manually end auctions
    print("\n" + "=" * 80)
    print("ENDING AUCTIONS")
    print("=" * 80)
    
    auction1.end_auction()
    auction2.end_auction()
    auction3.end_auction()  # Will not meet reserve
    
    # Process ended auctions
    platform.process_ended_auctions()
    
    # Display user statistics
    print("\n" + "=" * 80)
    print("USER STATISTICS")
    print("=" * 80)
    
    for user in [alice, bob, charlie, diana]:
        stats = platform.get_user_statistics(user)
        print(f"\n{user.username}:")
        for key, value in stats.items():
            if isinstance(value, float):
                print(f"  {key}: ${value:,.2f}")
            else:
                print(f"  {key}: {value}")
    
    # Search auctions
    print("\n" + "=" * 80)
    print("SEARCHING AUCTIONS")
    print("=" * 80)
    
    search_results = platform.search_auctions("MacBook")
    print(f"\nSearch results for 'MacBook': {len(search_results)}")
    for result in search_results:
        print(f"  - {result.title} (${result.current_bid:.2f})")
    
    # Generate platform report
    print("\n" + platform.generate_platform_report())