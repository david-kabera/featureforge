"""
Realistic e-commerce event generator
Simulates user behavior: browse -> cart -> purchase
"""

import json
import random
import time
from datetime import datetime, timedelta
from faker import Faker
from kafka import KafkaProducer

fake = Faker()

# Product catalog
CATEGORIES = ['electronics', 'clothing', 'home', 'books', 'toys']
PRODUCTS = {
    'electronics': ['laptop', 'phone', 'tablet', 'headphones', 'camera'],
    'clothing': ['shirt', 'jeans', 'jacket', 'shoes', 'dress'],
    'home': ['lamp', 'chair', 'table', 'rug', 'curtains'],
    'books': ['fiction', 'biography', 'cookbook', 'textbook', 'comic'],
    'toys': ['lego', 'doll', 'puzzle', 'board_game', 'action_figure']
}

class UserSession:
    """Simulates a realistic user shopping session"""

    def __init__(self, user_id):
        self.user_id = user_id
        self.session_id = f"session_{fake.uuid4()[:8]}"
        self.start_time = datetime.utcnow()
        self.events = []

    def generate_session(self):
        """Generate a realistic session: 3-7 product views, maybe cart, maybe ourchase"""
        num_views  = random.randint(3,7)
        category = random.choice(CATEGORIES)

        for i in range(num_views):
            product_type = random.choice( PRODUCTS[category])
            product_id = f"prod_{category}_{product_type}_{random.randint(1000,9999)}"
            
            # View event
            view_event = {
                "event_id": f"evt_{fake.uuid4()[:12]}",
                "event_type": "product_view",
                "user_id": self.user_id,
                "product_id": product_id,
                "category": category,
                "timestamp": (self.start_time + timedelta(seconds=i*30)).isoformat(),
                "session_id": self.session_id
            }
            self.events.append(view_event)

            # 30% chance to add to cart
            if random.random() < 0.3:
                cart_event = {
                    "event_id": f"evt_{fake.uuid4()[:12]}",
                    "event_type": "add_to_cart",
                    "user_id": self.user_id,
                    "product_id": product_id,
                    "quantity": random.randint(1, 3),
                    "price": round(random.uniform(10,500), 2),
                    "timestamp": (self.start_time + timedelta(seconds=i*30 + 10)).isoformat(),
                    "session_id": self.session_id
                }
                self.events.append(cart_event)

                # 50% of carted items get purchased
                if random.random() < 0.5:
                    purchase_event = {
                        "event_id": f"evt_{fake.uuid4()[:12]}",
                        "event_type": "purchase",
                        "user_id": self.user_id,
                        "product_id": product_id,
                        "quantity": cart_event['quantity'],
                        "amount": cart_event['price'] * cart_event['quantity'],
                        "timestamp": (self.start_time + timedelta(seconds=i*30 + 20)).isoformat(),
                        "session_id": self.session_id
                    }
                    self.events.append(purchase_event)

        return self.events
    
def generate_events(num_users=100, events_per_second=10):
    """
    Generate continuous stream of events

    Args:
        num_users: Number of unique users to simulate
        events_per_second: Target event generation rate
           
    """ 

    # Create Kafka producer
    producer = KafkaProducer(
        bootstrap_servers=['localhost:9092'],
        value_serializer=lambda v:json.dumps(v).encode('utf-8')
    )

    # Generate user pool
    users = [f"user_{i:04d}" for i in range(num_users)]

    print(f"🚀 Starting new event generator...")
    print(f"    Users: {num_users}")
    print(f"    Target: {events_per_second} events/sec")
    print(f"    Topic: user-events")
    print(f"    Press Cttrl+C to stop\n")

    event_count = 0

    try: 
        while True:
            # Pick a random user
            user_id = random.choice(users)

            # Generate session
            session = UserSession(user_id)
            events = session.generate_session()

            # Send events to Kafka
            for event in events:
                producer.send('user-events', value=event)
                event_count += 1

                # Print sample events
                if event_count % 100 == 0:
                    print(f"Sent {event_count} events | Latest: {event['event_type']} by {event['user_id']}")


                # Rate limiting
                time.sleep(1.0 / events_per_second)

    except KeyboardInterrupt:
        print(f"\n✅ Stopped. Total events sent: {event_count}")
        producer.close()


if __name__ == "__main__":
    # Start generating events
    generate_events(num_users=100, events_per_second=5)