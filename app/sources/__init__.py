from app.sources.github import GitHubSource
from app.sources.hackernews import HackerNewsSource
from app.sources.reddit import RedditSource


SOURCE_REGISTRY = {
    "hackernews": HackerNewsSource,
    "github": GitHubSource,
    "reddit": RedditSource,
}
