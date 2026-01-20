# Data Model

## Scenario: E-commerce Recommendation 

### Events We Track

**1. Product View Event**
```json
{
    "event_id": "evt_123",
    "event_type": "product_view",
    "user_id": "user_456",
    "product_id": "prod_789",
    "category": "electronics",
    "timestamp": "2026-01-20T10:30:00Z",
    "session_id": "session_abc"
}
```

**2. Add to Cart Event**
```json
{
    "event_id": "evt_124",
    "event_type": "add_to_cart",
    "user_id": "user_456",
    "product_id": "prod_789",
    "quantity": 1,
    "price": 299.99,
    "timestamp": "2026-01-20T10:32:00Z",
    "session_id": "session_abc"
}
```

**3. Purchase Event**
```json
{
    "event_id": "evt_125",
    "event_type": "purchase",
    "user_id": "user_456",
    "product_id": "product_789",
    "quantity": 1,
    "amount": 299.99,
    "timestamp": "2026-01-20-T10:35:00Z",
    "session_id": "session_abc"
}
```

## Features to Compute

### Real-Time Features (Streaming)
- `views_last_1h` - Product views in last hour
- `views_last_24h` - Product_views in last 24 hours
- `carts_last_1h` - Add-to-cart events in last hour
- `purchases_last_24h` - Purchases in last 24 hours
- `unique_products_viewed_24h` - Distinct products viewed 
- `avg_session_duration_7d` - Average session length

### Batch Features 
- `lifetime_puchases` - Total historical purchases
- `lifetime_spend` - Total amount spent
- `favorite_category` - Most frequently browsed category