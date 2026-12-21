import asyncio
import sqlite3
from contextlib import closing
from pathlib import Path

from langchain_core.messages import AIMessage

from state import Evidence, ResearchInput

DATA = Path(__file__).resolve().parents[1] / "data" / "ventas.sql"


def search_sales(periods: list[str], source: str) -> dict[str, Evidence]:
    """Consulta exclusivamente los meses solicitados en una fuente."""
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript(DATA.read_text(encoding="utf-8-sig"))
        placeholders = ",".join("?" for _ in periods)
        rows = db.execute(
            f"SELECT mes, unidades FROM ventas WHERE fuente = ? AND mes IN ({placeholders})",
            (source, *periods),
        )
        return {month: Evidence(units=n, source=source) for month, n in rows}


async def research(state: ResearchInput):
    source = "archivo" if state["archive"] else "actual"
    found = await asyncio.to_thread(search_sales, state["pending"], source)
    detail = (
        ", ".join(f"{m} = {v['units']}" for m, v in found.items()) or "sin registros"
    )
    return {
        "batch": found,
        "messages": [
            AIMessage(name="Investigador", content=f"Ventas ({source}): {detail}.")
        ],
    }
