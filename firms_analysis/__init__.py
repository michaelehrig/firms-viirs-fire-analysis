"""
firms_analysis
==============

A small learning project for downloading and visualising NASA FIRMS
(Fire Information for Resource Management System) VIIRS hotspot data
for a set of notable Australian bushfires.

Modules
-------
config  : constants, credentials, and the `FIRE_CASES` dataset
fetch   : downloading, caching, and cleaning FIRMS CSV data
geo     : GeoPandas/Shapely helpers (points, grids, centroids)
plots   : matplotlib/contextily map and chart generation
main    : orchestrates fetch -> clean -> plot for every fire case
"""

from .config import FireCase, FIRE_CASES

__all__ = ["FireCase", "FIRE_CASES"]
