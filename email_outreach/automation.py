from __future__ import annotations

import csv
import smtplib
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path
from typing import Iterable


@dataclass
class Contact:
    email: str
    name: str = ""
    company: str = ""
    title: str = ""
    industry: str = ""


@dataclass
class EmailJob:
    to_email: str
    subject: str
    body: str
    contact_name: str
    company: str


@dataclass
class SendResult:
    to_email: str
    subject: str
    status: str
    mode: str
    timestamp_utc: str
    error: str = ""


class SafeDict(dict[str, str]):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def load_contacts(csv_path: str) -> list[Contact]:
    with open(csv_path, newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        contacts: list[Contact] = []
        for row in reader:
            email = (row.get("email") or "").strip()
            if not email:
                continue
            contacts.append(
                Contact(
                    email=email,
                    name=(row.get("name") or "").strip(),
                    company=(row.get("company") or "").strip(),
                    title=(row.get("title") or "").strip(),
                    industry=(row.get("industry") or "").strip(),
                )
            )
    return contacts


def load_template(template_path: str) -> str:
    return Path(template_path).read_text(encoding="utf-8")


def build_template_context(contact: Contact, extra_context: dict[str, str] | None = None) -> SafeDict:
    context = SafeDict(
        Name=contact.name,
        FirstName=contact.name.split()[0] if contact.name else "",
        Email=contact.email,
        Company=contact.company,
        Title=contact.title,
        Industry=contact.industry,
    )
    if extra_context:
        context.update(extra_context)
    return context


def render_text(template: str, contact: Contact, extra_context: dict[str, str] | None = None) -> str:
    return template.format_map(build_template_context(contact, extra_context))


def create_email_job(
    contact: Contact,
    subject_template: str,
    body_template: str,
    extra_context: dict[str, str] | None = None,
) -> EmailJob:
    return EmailJob(
        to_email=contact.email,
        subject=render_text(subject_template, contact, extra_context),
        body=render_text(body_template, contact, extra_context),
        contact_name=contact.name,
        company=contact.company,
    )


class SMTPSender:
    def __init__(
        self,
        smtp_host: str,
        smtp_port: int,
        username: str = "",
        password: str = "",
        use_tls: bool = True,
    ) -> None:
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.use_tls = use_tls

    def send(self, job: EmailJob, from_email: str) -> None:
        message = EmailMessage()
        message["From"] = from_email
        message["To"] = job.to_email
        message["Subject"] = job.subject
        message.set_content(job.body)

        with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=20) as smtp:
            if self.use_tls:
                smtp.starttls()
            if self.username:
                smtp.login(self.username, self.password)
            smtp.send_message(message)


class OutreachAutomationService:
    def __init__(self, sender: SMTPSender | None = None) -> None:
        self.sender = sender

    def run_campaign(
        self,
        contacts: Iterable[Contact],
        subject_template: str,
        body_template: str,
        from_email: str,
        dry_run: bool = True,
        extra_context: dict[str, str] | None = None,
    ) -> list[SendResult]:
        results: list[SendResult] = []

        for contact in contacts:
            job = create_email_job(contact, subject_template, body_template, extra_context)
            timestamp = datetime.now(timezone.utc).isoformat()

            if dry_run:
                results.append(
                    SendResult(
                        to_email=job.to_email,
                        subject=job.subject,
                        status="previewed",
                        mode="dry-run",
                        timestamp_utc=timestamp,
                    )
                )
                continue

            if self.sender is None:
                raise ValueError("SMTP sender is required when dry_run is False")

            try:
                self.sender.send(job, from_email=from_email)
                results.append(
                    SendResult(
                        to_email=job.to_email,
                        subject=job.subject,
                        status="sent",
                        mode="live",
                        timestamp_utc=timestamp,
                    )
                )
            except Exception as exc:
                results.append(
                    SendResult(
                        to_email=job.to_email,
                        subject=job.subject,
                        status="failed",
                        mode="live",
                        timestamp_utc=timestamp,
                        error=str(exc),
                    )
                )

        return results


def export_send_log(results: Iterable[SendResult], output_path: str) -> None:
    fieldnames = ["to_email", "subject", "status", "mode", "timestamp_utc", "error"]
    with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for result in results:
            writer.writerow(asdict(result))
