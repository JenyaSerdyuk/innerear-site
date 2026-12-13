# Isolated reservation preview
Use Cloudflare Pages with Functions on a separate preview domain. Static GitHub Pages alone will deliberately show a retry error.
Create a separate D1 database per site and deployment environment. Apply db/requests.sql and bind LEADS. Configure rate limiting on POST /api/requests and restrict console access. Never put credentials in HTML.
Optional FORWARD_URL: configure the previous HTTPS destination for this site only after confirming its field mapping and consent. The durable source of truth is D1. mirror_http_ok means only a 2xx response; monitor and reconcile unconfirmed rows. Set a retention policy before collecting real leads.
Verify on preview: request once, match the receipt UUID to exactly one row, retry the same payload, simulate offline and verify the cart survives. A reservation is not a payment. Never ship from submitted prices. Confirm current totals separately.
