# Privacy policy

Last updated 9 December 2026. This policy covers the hosted mensa-mcp server
(`https://mensa-mcp-995004435250.europe-west6.run.app/mcp`) and the `mensa-mcp` package.

## Who runs it

mensa-mcp is a personal open-source project by Patrick Moore, run from Zurich, Switzerland.
It is not a company and is not affiliated with UZH, ETH Zurich, ZFV, SV Group or food2050.
Contact: [GitHub issues](https://github.com/patrickemoore/mensa-mcp/issues), or for anything
private, [a private security report](https://github.com/patrickemoore/mensa-mcp/security/advisories/new).

## What it collects

There are no accounts, no sign-in, no cookies and no analytics.

- **Tool arguments.** When your assistant calls a tool, the server receives the arguments it
  sends, such as a canteen name, a date, a campus or allergens to avoid. It uses them to
  answer that one call and does not log or store them.
- **Request logs.** Google Cloud Run, which hosts the server, writes a standard log line
  for every HTTP request: time, path (`/mcp`), status, latency, your IP address and your
  client's User-Agent. The request body, and so your tool arguments, is not logged.
- **Conversations.** The server never sees your conversation, memory, files or account. It
  only gets the arguments of the tool calls your assistant makes.

## How it is used

Only to answer tool calls and to keep the service running: request logs are read to fix
errors and to watch costs. Nothing is used for advertising, profiling or training models,
and nothing is sold.

## Where it goes

- **Menu sources.** To answer a call, the server fetches public menu pages from
  app.food2050.ch (UZH) and idapps.ethz.ch (ETH). These requests come from the server, carry
  none of your arguments beyond the canteen and week being looked up, and never include your
  IP address.
- **Hosting.** Google Cloud (region europe-west6, Zurich) processes request logs as the
  hosting provider, under [Google's Cloud privacy terms](https://cloud.google.com/terms/cloud-privacy-notice).
- No one else receives any data.

## How long it is kept

Menus are cached in memory for one hour and are not about you. Request logs are kept for 30
days, Cloud Logging's default, and then deleted. Nothing else is stored.

## Running it yourself

If you run `mensa-mcp` locally (`uvx mensa-mcp`) it talks only to the menu sources above,
and nothing reaches the project. If you host your own instance, you are its operator and
this policy does not cover it.

## Your rights

You can ask what data about you exists, or ask for it to be deleted, through the contacts
above. Because logs are not linked to any identity, an IP address and an approximate time are
needed to find them. Swiss data protection law (revFADP) applies.

## Changes

Changes to this policy are made in this file, so its
[history](https://github.com/patrickemoore/mensa-mcp/commits/main/docs/privacy.md) shows
every version.
