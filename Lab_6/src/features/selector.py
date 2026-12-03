from __future__ import annotations

from typing import Optional, Union

from sklearn.feature_selection import SelectKBest, f_regression


def build_selector(k: Optional[Union[int, str]] = 15):
    """Повертає крок відбору ознак SelectKBest(f_regression) або 'passthrough'."""
    if k is None or k == "all":
        return "passthrough"
    return SelectKBest(score_func=f_regression, k=int(k))
