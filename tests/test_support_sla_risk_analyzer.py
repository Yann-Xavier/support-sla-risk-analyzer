import unittest
from pathlib import Path
import sys


sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from support_sla_risk_analyzer import Ticket, calculate_ticket_risk  # noqa: E402


class SupportSlaRiskAnalyzerTest(unittest.TestCase):
    def test_expired_critical_ticket_receives_high_score(self):
        ticket = Ticket(
            ticket_id="T1",
            account_name="Conta Teste",
            category="integracao",
            priority="critical",
            status="open",
            opened_hours_ago=10,
            sla_hours=6,
            owner="Ana",
        )

        risk = calculate_ticket_risk(ticket)

        self.assertTrue(risk.is_sla_expired)
        self.assertGreaterEqual(risk.risk_score, 20)
        self.assertIn("Escalar", risk.recommended_action)

    def test_closed_ticket_does_not_count_as_expired(self):
        ticket = Ticket(
            ticket_id="T2",
            account_name="Conta Teste",
            category="acesso",
            priority="low",
            status="closed",
            opened_hours_ago=48,
            sla_hours=24,
            owner="Ana",
        )

        risk = calculate_ticket_risk(ticket)

        self.assertFalse(risk.is_sla_expired)


if __name__ == "__main__":
    unittest.main()
