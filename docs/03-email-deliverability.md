# 3. Email deliverability for cold outreach on a near-zero budget

Cold email from a brand-new domain usually lands in spam. Setup on shared cPanel hosting:

| Step | Detail |
| --- | --- |
| Domain mailbox | Sending from the business domain, never a personal Gmail |
| SPF + DKIM | Validated in the hosting panel |
| DMARC | `v=DMARC1; p=none; rua=mailto:<owner>` to collect reports before enforcing |
| Blocklist incident | Sending IP was listed on Barracuda; host support rotated the outgoing IP, re-tested clean |
| Warm-up | 4 days of 3–4 real two-way conversations per day before any cold email |
| Sending rules | One email at a time (no BCC), 5–10 minute gaps, max 5/day rising to 10/day, pause during holidays, stop 2–3 days on any bounce or spam report |
| Content | No links in the first email, plain text, honest subject, opt-out line |

**Measured:** mail-tester.com score **9.5/10** after setup, **9.6/10** after the IP change and warm-up.
