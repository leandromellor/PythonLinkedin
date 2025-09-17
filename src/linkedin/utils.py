def load_env():
    """Load environment variables from the .env file."""
    from dotenv import load_dotenv
    import os

    load_dotenv()

def send_notification(message):
    """Send a notification after a job application is submitted."""
    # This is a placeholder for notification logic
    print(message)