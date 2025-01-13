import os  # Used for reading environment variables
import redis  # Redis client library
import json  # For serializing and deserializing data

# Environment variables for Redis configuration
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")  # Redis hostname (default: localhost)
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))  # Redis port (default: 6379)
REDIS_TTL = 60 * 60 * 24 * 2  # Time-to-live for stored keys (2 days)

# Initialize a Redis client
redis_client = redis.StrictRedis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

def save_email_to_redis(email_id: str, email_data: dict) -> None:
    """
    Saves an email to Redis with a specified TTL.
    
    Args:
        email_id (str): Unique identifier for the email.
        email_data (dict): Email content and metadata to store.
    """
    redis_client.set(email_id, json.dumps(email_data), ex=REDIS_TTL)

def get_all_emails_from_redis() -> list:
    """
    Retrieves all emails stored in Redis.
    
    Returns:
        list: A list of tuples, where each tuple contains the key (email_id)
              and its associated data (as a dictionary).
    """
    # Retrieve all keys in the Redis database
    keys = redis_client.keys("*")
    emails = []
    for key in keys:
        # Fetch and deserialize each email's data
        email_data = json.loads(redis_client.get(key))
        emails.append((key, email_data))
    return emails
