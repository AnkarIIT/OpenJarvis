"""Model router with fallback logic.

Provides model selection and fallback chain management for the Hermes agent.
"""

from __future__ import annotations

from typing import List, Optional


class ModelRouter:
    """Router that selects models with fallback logic.

    Responsible for choosing the appropriate model for a given API call,
    with support for fallback chains when the primary model fails or is unavailable.
    """

    def __init__(
        self,
        primary: str,
        fallbacks: Optional[List[str]] = None,
        preference_order: Optional[List[str]] = None,
    ):
        """Initialize the model router.

        Args:
            primary: The primary model name to use.
            fallbacks: List of fallback model names in order of preference.
            preference_order: Optional override for model preference ordering.
        """
        self.primary = primary
        self.fallbacks = fallbacks or []
        self._index = 0
        self._used: List[str] = []

    def current(self) -> str:
        """Get the currently selected model."""
        return self.primary

    def next_fallback(self) -> Optional[str]:
        """Get the next fallback model in the chain.

        Returns:
            The next model to try, or None if no more fallbacks available.
        """
        if self._index < len(self.fallbacks):
            model = self.fallbacks[self._index]
            self._index += 1
            self._used.append(model)
            return model
        return None

    def reset(self) -> None:
        """Reset the fallback chain index."""
        self._index = 0
        self._used = []

    def resolve(self, available_models: List[str]) -> str:
        """Resolve the best model from the available list.

        Args:
            available_models: List of model names that are available/configured.

        Returns:
            The selected model name.
        """
        # Try primary first
        if self.primary in available_models:
            return self.primary

        # Try fallbacks
        for model in self.fallbacks:
            if model in available_models:
                return model

        # Fall back to first available model
        if available_models:
            return available_models[0]

        return self.primary


class FallbackChain:
    """Manages a chain of models with cooldown and health tracking.

    Tracks model usage success/failure and automatically routes to
    the next model in the chain when a model proves unhealthy.
    """

    def __init__(self, primary: str, fallbacks: List[str]):
        """Initialize the fallback chain.

        Args:
            primary: The primary model name.
            fallbacks: List of fallback model names in order of preference.
        """
        self.primary = primary
        self.fallbacks = fallbacks or []
        self._current_index = 0  # 0 = primary, 1+ = fallbacks
        self._health: Dict[str, dict] = {
            primary: {"successes": 0, "failures": 0, "last_used": 0},
        }
        for fallback in fallbacks:
            self._health[fallback] = {"successes": 0, "failures": 0, "last_used": 0}

    def record_success(self, model: str) -> None:
        """Record a successful model usage."""
        if model in self._health:
            self._health[model]["successes"] += 1
            self._health[model]["last_used"] = __import__("time").time()
            # If we were using a fallback, go back to primary
            if self._current_index > 0:
                self._current_index = 0

    def record_failure(self, model: str) -> None:
        """Record a model failure and potentially switch.

        Args:
            model: The model that failed.
        """
        if model in self._health:
            self._health[model]["failures"] += 1
            self._health[model]["last_used"] = __import__("time").time()

            # If this is the current model and it has too many failures, switch
            if self._current_index == 0 and model == self.primary:
                # Primary failed, try first fallback
                if self.fallbacks:
                    self._current_index = 1

    def switch_to(self, model: str) -> None:
        """Explicitly switch to a specific model.

        Args:
            model: The model name to switch to.
        """
        if model == self.primary:
            self._current_index = 0
        elif model in self.fallbacks:
            self._current_index = self.fallbacks.index(model) + 1
        else:
            # Unknown model, go to primary
            self._current_index = 0

    def current_model(self) -> str:
        """Get the current model in the chain."""
        if self._current_index == 0:
            return self.primary
        elif self._current_index <= len(self.fallbacks):
            return self.fallbacks[self._current_index - 1]
        return self.primary

    def available_models(self) -> List[str]:
        """Get all models in the chain that are tracked."""
        return list(self._health.keys())


def resolve_model_with_fallback(
    requested: str,
    available: List[str],
    fallback_chain: Optional[List[str]] = None,
) -> str:
    """Resolve a model name with fallback logic.

    Args:
        requested: The model name requested by the user/config.
        available: List of models actually available/configured.
        fallback_chain: Optional additional fallback models.

    Returns:
        The best available model name.
    """
    # First check if requested is available
    if requested in available:
        return requested

    # Build candidate list
    candidates = []
    if fallback_chain:
        candidates.extend(fallback_chain)
    candidates.append(requested)

    # Try each candidate
    for candidate in candidates:
        if candidate in available:
            return candidate

    # Return first available as last resort
    if available:
        return available[0]

    return ""