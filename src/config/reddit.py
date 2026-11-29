"""Pydantic models for Reddit client settings."""
from pydantic import BaseModel

from config.settings import HeadlessSettings


class RedditConfig(BaseModel):
    """Encapsulate and validate Reddit client configuration attributes."""
    client_id: str | None
    client_secret: str | None
    user_agent: str | None
    username: str | None
    password: str | None


class SubredditConfig(BaseModel):
    """Encapsulate and validate subreddit configuration attributes."""
    name: str
    limit: int


def create_subreddit_configs(settings: HeadlessSettings) -> list[SubredditConfig]:
    """Create a list of SubredditConfig instances based on the provided settings."""
    return [
        SubredditConfig(name='udemyfreebies',
                        limit=settings.udemy_freebies_limit),
        SubredditConfig(name='udemyfreeebies',
                        limit=settings.udemy_freeebies_limit),
        SubredditConfig(name='udemyfreecourses',
                        limit=settings.udemy_free_courses_limit),
    ]
