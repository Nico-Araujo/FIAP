"""Visible API fallback. Strict evaluations inject their own client and bypass this."""
import os
import threading
import time
from .llm_client import MockLLM, ProviderError, OutputRejected
from ..config import provider_name
from ..observability import event

_lock = threading.Lock()
_retry_at = 0.0

def fallback_enabled():
    return os.getenv('LLM_FALLBACK', 'mock') == 'mock'

def run_with_fallback(operation, request_id):
    global _retry_at
    configured = provider_name()
    reason = None
    if configured == 'gemini' and fallback_enabled():
        with _lock:
            if time.monotonic() < _retry_at:
                reason = 'provider_cooldown'
    if reason is None:
        try:
            result = operation(None)
            return {**result, 'fallback': False, 'provedor_configurado': configured}
        except (ProviderError, OutputRejected) as exc:
            if configured != 'gemini' or not fallback_enabled():
                raise
            reason = 'output_rejected' if isinstance(exc, OutputRejected) else 'provider_unavailable'
            if isinstance(exc, ProviderError):
                with _lock:
                    _retry_at = time.monotonic() + float(os.getenv('LLM_RETRY_COOLDOWN_SECONDS', '60'))
    # Both attempts use the same retrieval, citation and output validation rules.
    result = operation(MockLLM())
    used = result['provedor'] == 'mock'
    if used:
        event('fallback_used', request_id=request_id, provider='mock',
              model=result['modelo'], error_category=reason)
    return {**result, 'fallback': used, 'provedor_configurado': configured,
            **({'aviso': 'Gemini indisponível ou resposta rejeitada na validação. Modo offline (MockLLM) utilizado.',
                'motivo_fallback': reason} if used else {})}
