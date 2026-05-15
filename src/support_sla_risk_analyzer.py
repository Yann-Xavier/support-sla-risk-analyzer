"""
Analisa risco de SLA em chamados de suporte.

O script prioriza tickets com base em vencimento, severidade e tempo restante.
Ele foi desenhado para ser simples de executar e facil de adaptar para dados reais.
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


PRIORITY_SCORE = {
    "low": 1,
    "medium": 3,
    "high": 6,
    "critical": 10,
}


@dataclass(frozen=True)
class Ticket:
    """Chamado de suporte usado na analise de SLA."""

    ticket_id: str
    account_name: str
    category: str
    priority: str
    status: str
    opened_hours_ago: int
    sla_hours: int
    owner: str


@dataclass(frozen=True)
class TicketRisk:
    """Resultado de risco calculado para um chamado."""

    ticket: Ticket
    is_sla_expired: bool
    remaining_hours: int
    risk_score: int
    recommended_action: str


def read_tickets(input_path: Path) -> list[Ticket]:
    """
    Le tickets em CSV.

    Args:
        input_path: Caminho do arquivo de entrada.

    Returns:
        Lista de chamados normalizados.
    """

    with input_path.open("r", encoding="utf-8", newline="") as file:
        rows = csv.DictReader(file)
        return [
            Ticket(
                ticket_id=row["ticket_id"],
                account_name=row["account_name"],
                category=row["category"],
                priority=row["priority"],
                status=row["status"],
                opened_hours_ago=int(row["opened_hours_ago"]),
                sla_hours=int(row["sla_hours"]),
                owner=row["owner"],
            )
            for row in rows
        ]


def calculate_ticket_risk(ticket: Ticket) -> TicketRisk:
    """
    Calcula risco operacional de SLA para um ticket.

    Args:
        ticket: Chamado analisado.

    Returns:
        Risco consolidado do chamado.
    """

    remaining_hours = ticket.sla_hours - ticket.opened_hours_ago
    is_sla_expired = ticket.status == "open" and remaining_hours < 0
    risk_score = PRIORITY_SCORE.get(ticket.priority, 0)

    if ticket.status == "open":
        risk_score += 4
    if is_sla_expired:
        risk_score += 12
    elif remaining_hours <= 2:
        risk_score += 7
    elif remaining_hours <= 6:
        risk_score += 4

    if is_sla_expired and ticket.priority in {"critical", "high"}:
        recommended_action = "Escalar imediatamente e atualizar o cliente com plano de acao."
    elif is_sla_expired:
        recommended_action = "Priorizar atendimento e registrar justificativa operacional."
    elif remaining_hours <= 2:
        recommended_action = "Atuar antes do vencimento e confirmar responsavel."
    else:
        recommended_action = "Manter na fila conforme prioridade."

    return TicketRisk(
        ticket=ticket,
        is_sla_expired=is_sla_expired,
        remaining_hours=remaining_hours,
        risk_score=risk_score,
        recommended_action=recommended_action,
    )


def analyze_tickets(tickets: list[Ticket]) -> list[TicketRisk]:
    """
    Analisa e ordena chamados por risco.

    Args:
        tickets: Lista de chamados.

    Returns:
        Chamados ordenados do maior para o menor risco.
    """

    risks = [calculate_ticket_risk(ticket) for ticket in tickets]
    return sorted(risks, key=lambda item: item.risk_score, reverse=True)


def summarize_by_category(risks: list[TicketRisk]) -> dict[str, int]:
    """
    Conta chamados vencidos por categoria.

    Args:
        risks: Lista de riscos calculados.

    Returns:
        Dicionario categoria -> quantidade de vencidos.
    """

    counter: Counter[str] = Counter()
    for item in risks:
        if item.is_sla_expired:
            counter[item.ticket.category] += 1
    return dict(counter)


def summarize_by_account(risks: list[TicketRisk]) -> dict[str, int]:
    """
    Conta tickets abertos por cliente.

    Args:
        risks: Lista de riscos calculados.

    Returns:
        Dicionario cliente -> quantidade de tickets abertos.
    """

    grouped: defaultdict[str, int] = defaultdict(int)
    for item in risks:
        if item.ticket.status == "open":
            grouped[item.ticket.account_name] += 1
    return dict(grouped)


def build_markdown_report(risks: list[TicketRisk]) -> str:
    """
    Monta relatorio executivo em Markdown.

    Args:
        risks: Chamados analisados.

    Returns:
        Conteudo do relatorio.
    """

    total_tickets = len(risks)
    expired_tickets = sum(1 for item in risks if item.is_sla_expired)
    expired_percent = (expired_tickets / total_tickets * 100) if total_tickets else 0
    category_summary = summarize_by_category(risks)
    account_summary = summarize_by_account(risks)

    lines = [
        "# Relatorio de Risco de SLA",
        "",
        "## Resumo executivo",
        "",
        f"- Total de chamados: {total_tickets}",
        f"- Chamados com SLA vencido: {expired_tickets}",
        f"- Percentual vencido: {expired_percent:.1f}%",
        "",
        "## Vencidos por categoria",
        "",
    ]

    for category, total in sorted(category_summary.items(), key=lambda item: item[1], reverse=True):
        lines.append(f"- {category}: {total}")

    lines.extend(["", "## Clientes com chamados abertos", ""])
    for account_name, total in sorted(account_summary.items(), key=lambda item: item[1], reverse=True):
        lines.append(f"- {account_name}: {total}")

    lines.extend(
        [
            "",
            "## Fila prioritaria",
            "",
            "| Ticket | Cliente | Categoria | Prioridade | Restante | Score | Acao |",
            "|---|---|---|---|---:|---:|---|",
        ]
    )

    for item in risks:
        lines.append(
            "| "
            f"{item.ticket.ticket_id} | "
            f"{item.ticket.account_name} | "
            f"{item.ticket.category} | "
            f"{item.ticket.priority} | "
            f"{item.remaining_hours}h | "
            f"{item.risk_score} | "
            f"{item.recommended_action} |"
        )

    return "\n".join(lines) + "\n"


def save_report(output_path: Path, content: str) -> None:
    """
    Salva relatorio em Markdown.

    Args:
        output_path: Caminho de destino.
        content: Conteudo gerado.
    """

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")


def parse_arguments() -> argparse.Namespace:
    """Configura argumentos do CLI."""

    parser = argparse.ArgumentParser(description="Analisa risco de SLA em chamados de suporte.")
    parser.add_argument("--input", required=True, type=Path, help="CSV de tickets.")
    parser.add_argument("--output", required=True, type=Path, help="Arquivo Markdown de saida.")
    return parser.parse_args()


def main() -> None:
    """Executa a analise de SLA."""

    args = parse_arguments()
    tickets = read_tickets(args.input)
    risks = analyze_tickets(tickets)
    report = build_markdown_report(risks)
    save_report(args.output, report)
    print(f"Relatorio gerado em: {args.output}")


if __name__ == "__main__":
    main()
