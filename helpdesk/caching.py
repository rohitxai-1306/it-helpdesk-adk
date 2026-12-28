from google.adk.agents.context_cache_config import ContextCacheConfig


def create_cache():

    # Feature - Context caching: reuse large repeated input.
    return ContextCacheConfig(

        # Cache only when the previous prompt had at least this many tokens.
        min_tokens=4096,

        # Cache lifetime in seconds.
        ttl_seconds=600,

        # Maximum number of times one cache is reused before it is refreshed.
        cache_intervals=5,
    )


def training_manual():

    # Feature - Reference manual: stable fictional text, used to show repeated large context.
    return "\n".join(f"Demo device {number} belongs to training group {number % 5}." for number in range(600))
