"""BS Detector - Core module for detecting corporate buzzwords and jargon."""

from .detector import BSDetector
from .metrics import calculate_bs_metrics

__all__ = ['BSDetector', 'calculate_bs_metrics']
