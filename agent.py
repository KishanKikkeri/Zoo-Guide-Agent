"""Compatibility entry point for the original ADK layout."""
if __package__:
    from .zoo_guide.agent import root_agent
else:
    from zoo_guide.agent import root_agent
