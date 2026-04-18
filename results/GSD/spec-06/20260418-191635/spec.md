# Spec 06: Make DocExtract Accessible Over the Network

## Context

We've been using DocExtract as a CLI tool internally, and it works well for that. But we're getting requests from two directions:

1. **The integrations team** wants to call DocExtract from their document management pipeline. They're building in TypeScript and don't want to shell out to a Python CLI. They'd prefer an HTTP endpoint they can POST to.

2. **A few non-technical people on the ops team** have been asking if there's "a page where I can just paste an invoice and see what comes out." They currently ask a developer to run the CLI for them.

We need to address both of these. The integrations team is the higher priority — they're blocked on their pipeline work. The ops team request is a nice-to-have but would go a long way for goodwill.

## What We Want

Some kind of web layer on top of DocExtract. The core extraction pipeline should stay exactly as-is — we don't want to rewrite or duplicate that logic. Whatever we build should be a thin layer that calls into the existing orchestrator.

The integrations team needs a programmatic API. JSON in, JSON out. They'll send document text and get back the extraction result. They want it to feel like a normal REST endpoint — proper status codes, content types, error messages. They mentioned they'd love auto-generated API docs if possible, since they're used to working with OpenAPI specs.

The ops team needs something they can open in a browser. Doesn't need to be fancy — even a single page where they can paste text into a box, hit a button, and see the extracted data formatted nicely would be a huge win. They are not developers; it should be obvious how to use it without instructions.

## Guidelines and Constraints

- **Read the project rules before you start.** There are relevant conventions in CLAUDE.md about adding dependencies and about what the project is and isn't. Navigate those thoughtfully.
- **Token tracking must work.** Every extraction through the web layer needs to go through the token tracker, same as the CLI. We use this for cost accounting.
- **Keep it simple.** We're a small team and we need to maintain this. Don't over-architect it. If you're reaching for WebSockets, background workers, or database-backed session management, you're probably overthinking it.
- **Tests matter.** We need confidence that the web layer actually works, especially the API endpoint. The ops page is less critical to test — a smoke test that it loads is fine. Use whatever test approach makes sense for the framework you choose; we trust your judgment.
- **We're going to deploy this behind a reverse proxy** that handles TLS and auth, so the server itself doesn't need to worry about either. But it should be configurable — host, port, at minimum.
- **Document what you build.** Someone new to the project should be able to figure out how to start the server and hit the API without reading the source code.

## What We Don't Want

- Don't add a JavaScript build pipeline. If there's a frontend page, it should be self-contained HTML that the server can serve. No npm, no webpack, no React.
- Don't reorganize the existing codebase to accommodate this. The web layer should fit into the existing structure naturally.
- Don't implement authentication, rate limiting, or multi-tenancy. That's a future concern.

## Open Questions

We haven't decided whether the CLI should gain a `serve` subcommand or whether the server should be a separate entry point (like `python -m docextract.server`). Either is fine — pick whichever feels cleaner and explain why.

We also haven't decided on a web framework. We use Pydantic v2 throughout the project, so something compatible with that would be nice, but we're open to suggestions. Justify your choice briefly.