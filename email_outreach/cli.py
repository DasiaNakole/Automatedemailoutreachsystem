from __future__ import annotations

import argparse
import sys

from email_outreach.automation import (
    OutreachAutomationService,
    SMTPSender,
    export_send_log,
    load_contacts,
    load_template,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Send personalized email outreach from a CSV contact list."
    )
    parser.add_argument("--contacts", required=True, help="Path to contacts CSV")
    parser.add_argument("--subject", required=True, help="Subject template")
    parser.add_argument("--template", required=True, help="Body template file path")
    parser.add_argument("--from-email", required=True, help="Sender email address")
    parser.add_argument("--output-log", default="email_send_log.csv", help="CSV send log path")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview emails without sending them",
    )
    parser.add_argument("--smtp-host", help="SMTP host for live sends")
    parser.add_argument("--smtp-port", type=int, default=587, help="SMTP port")
    parser.add_argument("--smtp-username", default="", help="SMTP username")
    parser.add_argument("--smtp-password", default="", help="SMTP password")
    parser.add_argument(
        "--no-tls",
        action="store_true",
        help="Disable STARTTLS for SMTP connections",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    contacts = load_contacts(args.contacts)
    body_template = load_template(args.template)

    if not contacts:
        print("Error: no contacts found in the CSV", file=sys.stderr)
        return 1

    sender = None
    if not args.dry_run:
        if not args.smtp_host:
            parser.error("--smtp-host is required unless --dry-run is used")
        sender = SMTPSender(
            smtp_host=args.smtp_host,
            smtp_port=args.smtp_port,
            username=args.smtp_username,
            password=args.smtp_password,
            use_tls=not args.no_tls,
        )

    try:
        service = OutreachAutomationService(sender=sender)
        results = service.run_campaign(
            contacts=contacts,
            subject_template=args.subject,
            body_template=body_template,
            from_email=args.from_email,
            dry_run=args.dry_run,
        )
        export_send_log(results, args.output_log)
    except Exception as exc:  # pragma: no cover
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    sent_count = sum(1 for result in results if result.status == "sent")
    preview_count = sum(1 for result in results if result.status == "previewed")
    failed_count = sum(1 for result in results if result.status == "failed")
    print(
        f"Processed {len(results)} contacts: "
        f"{sent_count} sent, {preview_count} previewed, {failed_count} failed. "
        f"Log saved to {args.output_log}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
