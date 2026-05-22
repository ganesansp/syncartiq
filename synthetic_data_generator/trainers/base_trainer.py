"""Abstract base class shared by CTGANTrainer and TVAETrainer."""

from abc import ABC, abstractmethod
from typing import Any, List, Optional

import pandas as pd


class BaseTrainer(ABC):
    """
    Common interface for all tabular synthetic-data trainers.

    Both CTGANTrainer and TVAETrainer implement this interface so that
    pipelines are model-agnostic — they call load_or_train() and sample()
    without knowing which generative model is underneath.
    """

    @abstractmethod
    def load_or_train(
        self,
        table_name:       str,
        seed_df:          pd.DataFrame,
        discrete_columns: List[str],
        epochs_override:  Optional[int] = None,
    ) -> Any:
        """Return a trained model for *table_name* (loaded from cache or freshly trained)."""

    @abstractmethod
    def sample(self, model: Any, n: int) -> pd.DataFrame:
        """Draw *n* synthetic rows from a trained model."""

    @abstractmethod
    def delete_cached(self, table_name: str) -> bool:
        """Delete the cached model for *table_name*. Returns True if deleted."""

    @abstractmethod
    def list_cached(self) -> List[str]:
        """Return names of all cached model files (without extension)."""
