from datetime import datetime
from app.models.alert import PrometheusAlertMessage, StandardAlert, AlertSeverity, AlertStatus


def normalize_prometheus_alerts(webhook_data: dict) -> list[StandardAlert]:
    message = PrometheusAlertMessage(**webhook_data)
    standard_alerts = []

    for alert in message.alerts:
        severity_str = alert.get('labels', {}).get('severity', 'warning').lower()
        try:
            severity = AlertSeverity(severity_str)
        except ValueError:
            severity = AlertSeverity.WARNING

        status = AlertStatus(alert.get('status', 'firing'))

        sa = StandardAlert(
            alert_id=alert.get('fingerprint', ''),
            source="prometheus",
            name=alert.get('labels', {}).get('alertname', 'Unknown'),
            severity=severity,
            status=status,
            description=alert.get('annotations', {}).get('description', ''),
            summary=alert.get('annotations', {}).get('summary', ''),
            labels=alert.get('labels', {}),
            annotations=alert.get('annotations', {}),
            triggered_at=alert.get('startsAt', datetime.utcnow()),
        )
        sa.fingerprint = sa.generate_fingerprint()
        standard_alerts.append(sa)

    return standard_alerts