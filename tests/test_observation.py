from datetime import UTC, datetime, timedelta
from unittest import TestCase

from custom_components.shvac.observation import Sample, observe

NOW = datetime(2026, 12, 1, tzinfo=UTC)


def sample(value, age=0):
    return Sample(value, NOW - timedelta(seconds=age), max_age=60)


class ObservationTest(TestCase):
    def test_tpi_percentage_uses_its_explicit_scale(self):
        room = observe({"tpi": sample("1%")}, NOW, has_split=False)
        self.assertEqual(room.demand_kind, "TPI")
        self.assertEqual(room.demand.value, 0.01)

    def test_tpi_activity_and_physical_evidence_are_independent(self):
        room = observe(
            {
                "temperature": sample("19.5"),
                "target": sample(21),
                "tpi": sample(0),
                "demand": sample("on"),
                "radiator_activity": sample("heating"),
                "radiator_evidence": sample("off"),
                "split_activity": sample("idle"),
                "split_evidence": sample("on"),
            },
            NOW,
            has_split=True,
        )
        self.assertEqual(room.signals["temperature"].value, 19.5)
        self.assertEqual(room.signals["target"].value, 21)
        self.assertEqual(room.demand.value, 0)
        self.assertEqual(room.demand_kind, "TPI")
        self.assertEqual(room.signals["radiator_activity"].value, "heating")
        self.assertIs(room.signals["radiator_evidence"].value, False)
        self.assertEqual(room.source, "Split")

    def test_expired_tpi_falls_back_to_fresh_regulator_demand(self):
        room = observe(
            {
                "tpi": sample(0.7, age=60),
                "demand": sample("off"),
                "radiator_activity": sample("heating"),
                "radiator_evidence": sample("on", age=60),
            },
            NOW,
            has_split=False,
        )
        self.assertEqual(room.signals["tpi"].quality, "Scaduto")
        self.assertEqual(room.signals["radiator_evidence"].quality, "Scaduto")
        self.assertEqual(room.demand_kind, "Regolatore")
        self.assertIs(room.demand.value, False)
        self.assertEqual(room.source, "Sconosciuta")

    def test_bathroom_only_uses_radiator_and_distinguishes_missing_signals(self):
        room = observe(
            {
                "temperature": sample("nan"),
                "target": sample("unavailable"),
                "radiator_evidence": sample("off"),
                "split_evidence": sample("on"),
            },
            NOW,
            has_split=False,
        )
        self.assertEqual(room.source, "Nessuna")
        self.assertEqual(room.signals["temperature"].quality, "Mancante")
        self.assertEqual(room.signals["target"].quality, "Mancante")
        self.assertEqual(room.demand.quality, "Mancante")
        self.assertNotIn("split_evidence", room.signals)

    def test_both_sources_can_have_physical_evidence(self):
        room = observe(
            {"radiator_evidence": sample("on"), "split_evidence": sample("on")},
            NOW,
            has_split=True,
        )
        self.assertEqual(room.source, "Radiatore e split")

    def test_idle_reference_and_off_evidence_do_not_imply_other_source_is_off(self):
        room = observe(
            {
                "radiator_activity": sample("idle"),
                "radiator_evidence": sample("off"),
                "split_activity": sample("idle"),
            },
            NOW,
            has_split=True,
        )
        self.assertEqual(room.source, "Sconosciuta")
        self.assertEqual(room.demand.quality, "Mancante")
