"""
CTGANTrainer — trains one CTGAN model per table, caches to disk, and loads on demand.

Design:
  - Each table gets its own CTGAN instance (different feature sets, epochs, etc.)
  - Trained models are pickled under `models_dir/<table_name>.pkl`
  - Call `load_or_train()` — it trains only when the model file is absent or
    `force_retrain=True` is set in config.
  - `sample(model, n)` draws n synthetic rows and returns a DataFrame.
"""

import logging
import os
import pickle
import time
from typing import Any, Dict, List, Optional

import pandas as pd
from ctgan import CTGAN

from trainers.base_trainer import BaseTrainer

logger = logging.getLogger(__name__)


class CTGANTrainer(BaseTrainer):
    """
    Manages CTGAN model lifecycle (train → save → load → sample).

    Args:
        ctgan_cfg:    The ``config["ctgan"]`` sub-dict from ``config.json``.
        global_seed:  The top-level ``config["seed"]`` value (passed to CTGAN).
    """

    def __init__(self, ctgan_cfg: Dict[str, Any], global_seed: int = 42) -> None:
        self.models_dir    = ctgan_cfg.get("models_dir", "trained_models")
        self.epochs        = ctgan_cfg.get("epochs", 300)
        self.batch_size    = ctgan_cfg.get("batch_size", 500)
        self.generator_dim = tuple(ctgan_cfg.get("generator_dim", [256, 256]))
        self.discriminator_dim = tuple(
            ctgan_cfg.get("discriminator_dim", [256, 256])
        )
        self.force_retrain = ctgan_cfg.get("force_retrain", False)
        self.global_seed   = global_seed

        os.makedirs(self.models_dir, exist_ok=True)

    # ──────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────

    def load_or_train(
        self,
        table_name:       str,
        seed_df:          pd.DataFrame,
        discrete_columns: List[str],
        epochs_override:  Optional[int] = None,
    ) -> CTGAN:
        """
        Return a trained CTGAN model for *table_name*.

        Loads from disk when a cached model exists (unless force_retrain is set).
        Trains from scratch otherwise.
        """
        model_path = self._model_path(table_name)

        if os.path.exists(model_path) and not self.force_retrain:
            logger.info(
                "[%s] Found cached model at '%s'. Loading …", table_name, model_path
            )
            return self._load(model_path)

        logger.info(
            "[%s] No cached model found. Training CTGAN on %d seed rows …",
            table_name, len(seed_df),
        )
        return self._train_and_save(
            table_name, seed_df, discrete_columns,
            epochs_override or self.epochs,
            model_path,
        )

    def sample(self, model: CTGAN, n: int) -> pd.DataFrame:
        """Draw *n* synthetic rows from a trained CTGAN model."""
        logger.debug("Sampling %d rows from CTGAN model …", n)
        return model.sample(n)

    # ──────────────────────────────────────────
    # Internal helpers
    # ──────────────────────────────────────────

    def _train_and_save(
        self,
        table_name:       str,
        seed_df:          pd.DataFrame,
        discrete_columns: List[str],
        epochs:           int,
        model_path:       str,
    ) -> CTGAN:
        model = CTGAN(
            epochs             = epochs,
            batch_size         = self.batch_size,
            generator_dim      = self.generator_dim,
            discriminator_dim  = self.discriminator_dim,
            verbose            = True,
        )

        # Filter discrete_columns to only those present in seed_df
        valid_discrete = [c for c in discrete_columns if c in seed_df.columns]

        # Cap PyTorch's own intra-op thread pool. Combined with OMP_NUM_THREADS=1
        # set in main.py, this prevents the macOS Sequoia pthread_mutex_init crash
        # that fires when libomp tries to initialise multi-threaded workers.
        try:
            import torch
            torch.set_num_threads(1)
        except ImportError:
            pass

        logger.info(
            "[%s] CTGAN training started — %d epochs, batch_size=%d, seed_rows=%d",
            table_name, epochs, self.batch_size, len(seed_df),
        )
        t0 = time.time()
        model.fit(seed_df, discrete_columns=valid_discrete)
        elapsed = time.time() - t0

        logger.info(
            "[%s] CTGAN training complete in %.1f s (%d epochs).",
            table_name, elapsed, epochs,
        )

        self._save(model, model_path)
        logger.info("[%s] Model cached at '%s'.", table_name, model_path)
        return model

    def _model_path(self, table_name: str) -> str:
        return os.path.join(self.models_dir, f"{table_name}.pkl")

    @staticmethod
    def _save(model: CTGAN, path: str) -> None:
        with open(path, "wb") as fh:
            pickle.dump(model, fh)

    @staticmethod
    def _load(path: str) -> CTGAN:
        with open(path, "rb") as fh:
            return pickle.load(fh)

    def delete_cached(self, table_name: str) -> bool:
        """Delete the cached model for *table_name*. Returns True if deleted."""
        path = self._model_path(table_name)
        if os.path.exists(path):
            os.remove(path)
            logger.info("Deleted cached model: %s", path)
            return True
        return False

    def list_cached(self) -> List[str]:
        """Return names of all cached model files."""
        return [
            f.replace(".pkl", "")
            for f in os.listdir(self.models_dir)
            if f.endswith(".pkl")
        ]
