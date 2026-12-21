import asyncio
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

from graph import EXAMPLE, MAX_STEPS, graph


async def ask(query):
    return await graph.ainvoke({"messages": [("user", query)]})


class TestFlow(IsolatedAsyncioTestCase):
    async def test_archive(self):
        state = await ask(EXAMPLE)
        self.assertTrue(state["task_completed"])
        self.assertEqual(state["analysis"], {"delta": 400, "percent": 50})
        self.assertEqual(
            [m.name for m in state["messages"][1:]],
            [
                "Supervisor",
                "Investigador",
                "Supervisor",
                "Investigador",
                "Supervisor",
                "Analista",
                "Supervisor",
                "Sintesis",
            ],
        )

    async def test_concurrent(self):
        a, b = await asyncio.gather(
            ask("Ventas 2026-02 y 2026-03"), ask("Ventas 2025-02 y 2025-03")
        )
        self.assertEqual(a["steps"], 2)
        self.assertEqual(a["analysis"]["percent"], -10)
        self.assertIsNone(b["analysis"]["percent"])
        self.assertEqual(b["analysis"]["delta"], 960)
        self.assertTrue(set(a["evidence"]).isdisjoint(b["evidence"]))

    async def test_missing(self):
        state = await ask("Ventas 2024-04 y 2026-01")
        self.assertFalse(state["task_completed"])
        self.assertEqual(state["pending"], ["2024-04"])
        self.assertNotIn("Analista", [m.name for m in state["messages"]])

    async def test_invalid(self):
        for question in [
            "Ventas 2026-13 y 2025-02",
            "Ventas 2026-02 y 2026-02",
            "Clima",
        ]:
            state = await ask(question)
            self.assertEqual(state["steps"], 0)
            self.assertFalse(state["task_completed"])

    async def test_retry(self):
        with patch(
            "agents.analyst_agent.compare",
            side_effect=[{"delta": 0, "percent": 0}, {"delta": 400, "percent": 50}],
        ):
            state = await ask(EXAMPLE)
        self.assertTrue(state["task_completed"])
        self.assertEqual(state["steps"], 4)

    async def test_stop(self):
        with patch(
            "agents.analyst_agent.compare", return_value={"delta": 400, "percent": 5}
        ):
            state = await ask(EXAMPLE)
        self.assertFalse(state["task_completed"])
        self.assertEqual(state["steps"], MAX_STEPS)
        self.assertIn("Límite", state["messages"][-1].content)
