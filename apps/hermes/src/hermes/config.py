from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    jive_version: str = Field(alias="JIVE_VERSION", default="Not Specified")
    fallback_locale: str = "en"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load settings once per process; subsequent calls return the same object."""
    return Settings()


# Path of the results page, opened by the buttons on the summary page.
RESULTS_PAGE = "views/results.py"
# Written on the summary page when a rule is selected; used by
# the results page to pre-filter the rules widget.
FOCUS_RULE_KEY = "results_focus_rule"
FOCUS_SEVERITY_KEY = "results_focus_severity"
