"""Recomendações determinísticas para uma observação do contrato v1."""

from datetime import datetime, timezone
from math import floor, isfinite


AGENT_VERSION = "1.1"
DEFAULT_MARGIN = 8
LAST_BATCH_HOUR = 16
CLOSING_HOUR = 19
REQUIRED_COUNTS = {
    "stock_units": "estoque",
    "produced_units": "produção acumulada",
    "sold_units": "vendas acumuladas",
    "planned_batch_units": "lote planejado",
}


def parse_timestamp(value):
    moment = datetime.fromisoformat(value)
    if moment.utcoffset() is None:
        raise ValueError("O horário precisa incluir o fuso.")
    return moment


def _recommendation(action, status, quantity, code, reason, deadline=None):
    return {
        "action": action,
        "status": status,
        "quantity_units": quantity,
        "reason_code": code,
        "reason": reason,
        "act_by_at": deadline.isoformat() if deadline else None,
    }


def _maintain(code, reason):
    return _recommendation("maintain_plan", "no_action", 0, code, reason)


def recommend(record, *, as_of=None, margin=DEFAULT_MARGIN):
    """Aplica as restrições do agente à previsão disponível no horário de corte."""
    if type(margin) is not int or margin < 0:
        raise ValueError("A margem deve ser uma quantidade inteira não negativa.")

    window = record["window"]
    if window not in ("before_last_batch", "before_close"):
        raise ValueError("Janela de decisão desconhecida.")

    cutoff = parse_timestamp(record["cutoff_at"])
    decision_time = cutoff if as_of is None else parse_timestamp(as_of)
    if decision_time < cutoff:
        raise ValueError("O horário da avaliação antecede a observação.")

    snapshot = record["input"]
    missing = [label for key, label in REQUIRED_COUNTS.items() if snapshot.get(key) is None]
    if missing:
        fields = ", ".join(missing)
        return _recommendation(
            "review_data", "blocked", 0, "missing_operational_data",
            f"Confira os dados ausentes no corte: {fields}. A sobra ainda não pode ser calculada.",
        )

    for key in REQUIRED_COUNTS:
        if type(snapshot[key]) is not int or snapshot[key] < 0:
            raise ValueError(f"Quantidade inválida em {key}.")

    planned = snapshot["planned_batch_units"]
    if window == "before_close" and planned:
        raise ValueError("A janela antes do fechamento requer produção encerrada.")

    forecast = record["forecast"]
    surplus = forecast["expected_surplus_units"]
    stock = snapshot["stock_units"]
    if (
        forecast["status"] != "ok"
        or type(surplus) not in (int, float)
        or not isfinite(surplus)
        or not 0 <= surplus <= stock + planned
    ):
        raise ValueError("A previsão precisa estar dentro da quantidade disponível até o fechamento.")

    limit = max(0, floor(surplus) - margin)
    formatted_surplus = f"{surplus:g}".replace(".", ",")
    if not limit:
        return _maintain(
            "low_surplus",
            f"A sobra prevista é de {formatted_surplus} un. A margem de {margin} un. não deixa volume para intervir.",
        )

    if window == "before_last_batch":
        deadline = cutoff.replace(hour=LAST_BATCH_HOUR, minute=0, second=0, microsecond=0)
        quantity = min(limit, planned)
        if not quantity or decision_time >= deadline:
            return _maintain(
                "no_feasible_action", "Não há um lote pendente que possa ser ajustado dentro do prazo.",
            )
        return _recommendation(
            "reduce_next_batch", "pending_approval", quantity, "high_surplus_before_last_batch",
            f"A sobra prevista é de {formatted_surplus} un. Com margem de {margin} un., "
            f"o agente sugere reduzir {quantity} un. do lote pendente de {planned} un.",
            deadline,
        )

    pickup = record["context"]["redistribution"]
    if pickup is None:
        return _maintain("no_feasible_action", "O cenário não tem uma janela de retirada configurada.")

    eligible = pickup["eligible_units"]
    capacity = pickup["capacity_units"]
    if any(type(value) is not int or value < 0 for value in (eligible, capacity)):
        raise ValueError("A elegibilidade e a capacidade devem ser quantidades inteiras não negativas.")
    deadline = parse_timestamp(pickup["confirm_by_at"])
    closing = cutoff.replace(hour=CLOSING_HOUR, minute=0, second=0, microsecond=0)
    quantity = min(limit, stock, eligible, capacity)
    if not quantity or not decision_time < deadline <= closing:
        return _maintain(
            "no_feasible_action", "A retirada está fora do prazo ou não há quantidade elegível e capacidade disponíveis.",
        )

    return _recommendation(
        "offer_surplus", "pending_approval", quantity, "high_surplus_with_pickup",
        f"A sobra prevista é de {formatted_surplus} un. A oferta de {quantity} un. respeita "
        f"a margem de {margin} un., o estoque, as {eligible} un. elegíveis e a capacidade de {capacity} un.",
        deadline,
    )


def decision_receipt(scenario, request, *, as_of):
    """Valida uma escolha humana e devolve um registro para o cenário simulado."""
    if request.get("decision") not in ("approved", "dismissed"):
        raise ValueError("Escolha aprovar ou dispensar a sugestão.")
    record = next(
        (
            record for record in scenario["records"]
            if record["product_id"] == request.get("product_id")
            and record["cutoff_at"] == request.get("cutoff_at")
        ),
        None,
    )
    if record is None:
        raise ValueError("A observação solicitada não está disponível.")

    current = recommend(record, as_of=as_of)
    if current["status"] != "pending_approval" or request.get("expected") != current:
        raise ValueError("A sugestão mudou ou venceu. Confira a recomendação atual antes de decidir.")

    return {
        "source": "synthetic",
        "schema_version": scenario["schema_version"],
        "agent_version": AGENT_VERSION,
        "scenario_id": scenario["scenario_id"],
        "product_id": record["product_id"],
        "cutoff_at": record["cutoff_at"],
        "decision": request["decision"],
        "decided_at": as_of,
        "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        **current,
    }
