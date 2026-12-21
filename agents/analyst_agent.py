from langchain_core.messages import AIMessage

from state import Analysis, AnalystInput


def compare(before: int, after: int) -> Analysis:
    """Calcula la variación en unidades y en porcentaje sobre la base."""
    delta = after - before
    return Analysis(
        delta=delta, percent=round(100 * delta / before, 2) if before else None
    )


def analyze(state: AnalystInput):
    result = compare(*(state["evidence"][m]["units"] for m in state["periods"]))
    pct = result["percent"]
    relative = (
        f"{pct:+.2f} %" if pct is not None else "porcentaje indefinido (base cero)"
    )
    text = f"Diferencia de {result['delta']:+d} unidades, {relative}."
    return {"analysis": result, "messages": [AIMessage(name="Analista", content=text)]}
