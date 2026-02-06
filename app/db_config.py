"""
Database configuration for Tortoise ORM
Used by aerich for migrations
"""
from app.settings.config import settings

# Expose the TORTOISE_ORM configuration directly for aerich
TORTOISE_ORM = settings.TORTOISE_ORM