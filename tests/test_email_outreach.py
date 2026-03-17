import csv
import os
import tempfile
import unittest

from email_outreach.automation import (
    Contact,
    OutreachAutomationService,
    create_email_job,
    export_send_log,
    load_contacts,
    render_text,
)


class FakeSender:
    def __init__(self) -> None:
        self.sent = []

    def send(self, job, from_email: str) -> None:
        self.sent.append((job, from_email))


class EmailOutreachTests(unittest.TestCase):
    def test_load_contacts_reads_csv_rows(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "contacts.csv")
            with open(csv_path, "w", encoding="utf-8", newline="") as csv_file:
                csv_file.write("email,name,company,title,industry\n")
                csv_file.write("alex@example.com,Alex,Acme,Owner,Roofing\n")

            contacts = load_contacts(csv_path)

        self.assertEqual(len(contacts), 1)
        self.assertEqual(contacts[0].name, "Alex")

    def test_render_text_personalizes_placeholders(self) -> None:
        contact = Contact(
            email="alex@example.com",
            name="Alex Carter",
            company="Acme Roofing",
            title="Owner",
            industry="Roofing",
        )
        rendered = render_text("Hi {FirstName} from {Company}", contact)
        self.assertEqual(rendered, "Hi Alex from Acme Roofing")

    def test_create_email_job_builds_subject_and_body(self) -> None:
        contact = Contact(email="alex@example.com", name="Alex Carter", company="Acme Roofing")
        job = create_email_job(
            contact,
            subject_template="Quick follow-up for {Company}",
            body_template="Hi {FirstName}",
        )
        self.assertEqual(job.subject, "Quick follow-up for Acme Roofing")
        self.assertEqual(job.body, "Hi Alex")

    def test_run_campaign_dry_run_creates_preview_results(self) -> None:
        service = OutreachAutomationService()
        results = service.run_campaign(
            contacts=[Contact(email="alex@example.com", name="Alex")],
            subject_template="Hello {FirstName}",
            body_template="Hi {FirstName}",
            from_email="me@example.com",
            dry_run=True,
        )
        self.assertEqual(results[0].status, "previewed")
        self.assertEqual(results[0].mode, "dry-run")

    def test_run_campaign_live_uses_sender(self) -> None:
        sender = FakeSender()
        service = OutreachAutomationService(sender=sender)  # type: ignore[arg-type]
        results = service.run_campaign(
            contacts=[Contact(email="alex@example.com", name="Alex")],
            subject_template="Hello {FirstName}",
            body_template="Hi {FirstName}",
            from_email="me@example.com",
            dry_run=False,
        )
        self.assertEqual(len(sender.sent), 1)
        self.assertEqual(results[0].status, "sent")

    def test_export_send_log_writes_rows(self) -> None:
        service = OutreachAutomationService()
        results = service.run_campaign(
            contacts=[Contact(email="alex@example.com", name="Alex")],
            subject_template="Hello {FirstName}",
            body_template="Hi {FirstName}",
            from_email="me@example.com",
            dry_run=True,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "log.csv")
            export_send_log(results, output_path)
            with open(output_path, newline="", encoding="utf-8") as csv_file:
                rows = list(csv.DictReader(csv_file))

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "previewed")


if __name__ == "__main__":
    unittest.main()
