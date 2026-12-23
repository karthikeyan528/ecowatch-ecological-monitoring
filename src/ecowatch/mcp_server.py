
from mcp.server.fastmcp import FastMCP

from ecowatch.tools import (
    get_total_trees,
    get_health_distribution,
    get_poor_health_trees,
    get_tree_by_id,
    get_tallest_trees,
    get_species_health_distribution,
    get_ecological_risk_summary,
)

mcp = FastMCP("EcoWatch")


@mcp.tool()
def total_trees() -> int:
    """Return the total number of recorded trees."""
    return get_total_trees()


@mcp.tool()
def health_distribution() -> dict:
    """Return the number of observations in each tree health category."""
    return get_health_distribution()


@mcp.tool()
def poor_health_trees() -> list:
    """Return all tree observations marked as poor health."""
    return get_poor_health_trees()


@mcp.tool()
def search_tree(tree_id: str) -> list | None:
    """Find a tree observation using its unique tree ID."""
    result = get_tree_by_id(tree_id)

    if result is None:
        return None

    return list(result)


@mcp.tool()
def tallest_trees(limit: int = 5) -> list:
    """Return the tallest recorded trees, up to 20 observations."""
    limit = max(1, min(limit, 20))
    return [list(row) for row in get_tallest_trees(limit)]


@mcp.tool()
def species_health_distribution() -> list:
    """Return tree observation counts grouped by species and health status."""
    return get_species_health_distribution()


@mcp.tool()
def ecological_risk_summary() -> dict:
    """Summarise tree health observations, percentages and follow-up records."""
    return get_ecological_risk_summary()


if __name__ == "__main__":
    mcp.run()
