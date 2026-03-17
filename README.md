# Automated Email Outreach System

A portfolio-ready outreach automation tool that reads contacts from CSV, personalizes message templates, and previews or sends emails in bulk.

## Why This Sells

Businesses constantly need help with:

- follow-up automation
- outbound prospecting
- recruiting outreach
- customer communication workflows

This project shows you can turn a repetitive manual process into a reusable, structured system.

## Features

- imports contacts from CSV
- personalizes subject lines and email bodies
- supports placeholders like `{FirstName}`, `{Company}`, and `{Industry}`
- includes safe `--dry-run` mode for demos
- supports SMTP for live sending
- exports a CSV send log

## Demo Command

Setup:

```bash
cd /Users/dasiamitchell/Desktop/ContraWork/AutomatedEmailOutreachSystem
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run:

```bash
cd /Users/dasiamitchell/Desktop/ContraWork/AutomatedEmailOutreachSystem
source .venv/bin/activate
python -m email_outreach.cli \
  --contacts fixtures/contacts_sample.csv \
  --subject "Quick follow-up for {Company}" \
  --template fixtures/email_template.txt \
  --from-email "dasi@example.com" \
  --dry-run \
  --output-log email_send_log.csv
```

## Example Inputs

- contacts: [/Users/dasiamitchell/Desktop/ContraWork/AutomatedEmailOutreachSystem/fixtures/contacts_sample.csv](/Users/dasiamitchell/Desktop/ContraWork/AutomatedEmailOutreachSystem/fixtures/contacts_sample.csv)
- template: [/Users/dasiamitchell/Desktop/ContraWork/AutomatedEmailOutreachSystem/fixtures/email_template.txt](/Users/dasiamitchell/Desktop/ContraWork/AutomatedEmailOutreachSystem/fixtures/email_template.txt)

## Example Output

- send log: [/Users/dasiamitchell/Desktop/ContraWork/AutomatedEmailOutreachSystem/sample_email_log.csv](/Users/dasiamitchell/Desktop/ContraWork/AutomatedEmailOutreachSystem/sample_email_log.csv)

## Portfolio Positioning

Use this project title:

**Automated Email Outreach System**

Short summary:

Built a Python-based outreach tool that reads contacts from CSV, personalizes email templates, and previews or sends automated follow-up emails at scale.
