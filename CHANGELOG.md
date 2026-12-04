# Changelog

All notable changes to the EVVA Partner SDK for Python (`evva-partner`) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.1] - 2026-12-04

Signed builds. No API or behaviour change.

### Added

- Releases are built, tested and published by the release workflow of this repository on GitHub Actions, from the
  version tag, without a long-lived registry token: the sdist and the wheel on PyPI carry PEP 740 attestations (Trusted
  Publishing), and the GitHub release holds them and the CycloneDX SBOM, each with a GitHub build-provenance
  attestation. SECURITY.md shows how to verify them.

## [0.1.0] - 2026-12-04

The first public version. It targets version 1.4.0 of the Partner API (`API-Version: v1`).

### Added

- Synchronous (`EvvaPartnerClient`) and asyncio (`AsyncEvvaPartnerClient`) clients for the EVVA Partner API.
- OAuth 2.0 `client_credentials` authentication with `client_secret_basic`, `client_secret_post` and `private_key_jwt`
  (RS256, ES256); cached tokens renewed before expiry, one renewal at a time, one re-authentication on `401`, token
  revocation.
- `client.operations` / `aclient.operations`: one typed method for every operation the Partner API opens to
  integration applications, and the API's schemas as typed dictionaries (`evva_partner.schemas`). Every operation
  takes per-call extra headers (`headers={"X-Creator-Id": creator_id}`); the headers the SDK sends itself
  (`Authorization`, `Idempotency-Key`, `Partner-Approval-Id`, `X-Request-Id`, `User-Agent`, `Accept`,
  `Content-Type`, …) cannot be set that way (`ValueError`). Path parameters are typed as the API types them
  (`get_ai_workflow_revision(..., revision: int)`).
- An `iter_*` method for every paged list — the 19 cursor-paged lists (`cursor`, `before` or `after`, following
  `nextCursor` or `newer`) and the 6 offset-paged ones (`skip` + `take`: `OffsetPaginator` /
  `AsyncOffsetPaginator`), generated from the API description.
- Helpers for the common flows: accounts, conversations, messages (text, media, edits, retracts, status),
  pay-per-view messages and quotes, subscribers and fan lists, media (streamed and multipart uploads, fetch grants and
  downloads), content, profile, mass messages, automations, bulk sends and the event feed's consumer groups.
- Typed errors for every API error class, including `ApprovalRequiredError` for operations that need action approval
  (re-send with `approval_id` under the same key — `ApprovalRequiredError.idempotency_key` is the key the call was
  sent with), `RateLimitedError.level` and the conversation-coordination refusals. Which operations
  (or which of their fields) need approval is part of the operation table.
- Events are identified by `event_id`, the deduplication key on every transport; the event feed delivers in one
  deterministic order, webhooks in none.
- Message authorship declarations: `AI_AUTOMATED`, or `HUMAN_AUTHORED` / `AI_DRAFTED_HUMAN_SENT` with an operator
  reference.
- Message status in the API's words (`receipt`, `paid.purchased`) with `message_status_of`, and the buyer pseudonym on
  events (`Event.buyer_ref`).
- Conversation leases (`client.leases.hold`) with automatic renewal. Under a lease this client holds, the lease's
  current fencing token is attached to every write into the conversation — send, paid send, AI fan-reply send, bulk
  items, edit, retract, reaction, pin and unpin, through the helpers and `client.operations` alike — and a lost
  lease refuses the write locally (`LeaseLostError`) instead of sending it without the token. A write under the
  lease's token answered `409 STALE_FENCING_TOKEN` or `LEASE_HELD` (a bulk item too) marks the hold lost: later
  writes are refused locally and no release is sent for it. Fencing tokens are compared for equality only.
- The durable event feed consumer (`FeedConsumer`, `AsyncFeedConsumer`) with pluggable checkpoint and deduplication
  stores (`SQLiteStore` for durable state), at-least-once delivery and graceful shutdown.
- The realtime client (`RealtimeClient`) with acknowledgement after the handler, heartbeat, reconnect with full-jitter
  backoff, resume by the feed cursor and retry of refused upgrades with `Retry-After`; `PartnerEventStream` combines
  realtime and the feed.
- Webhook verification (Standard Webhooks) and receivers (`WebhookHandler`, `AsyncWebhookHandler`) with
  deduplication by event id; an example whose deduplication survives a restart.
- Typed polling for statuses without an event (`client.waits`): media processing, AI images, AI workflow and
  automation runs, scheduled posts.
- Support for Python 3.11, 3.12, 3.13 and 3.14.

### Changed before the first release

These changed while no version had been published, so no deprecation period applies.

- `client.messages.iter_after(creator_id, conversation_id, cursor=...)` reads forward with `listMessagesAfter`
  (`GET …/messages/after?cursor=`, following `newer`); it took `after=` and sent an `after` query parameter to
  `listMessages`, which has none. `client.messages.list(...)` no longer takes `after=`.
- `client.request(...)` refuses the SDK's own headers in `headers=` (`ValueError`) instead of letting them override
  the transport's (`idempotency_key=`, `approval_id=` and `request_id=` set those).
- `get_ai_workflow_revision`'s `revision` is an `int` (it was typed `str`).
- The hand-written helpers send only the query parameters the API description declares:
  `client.conversations.list|iter(creator_id, cursor=, take=)` (the `limit=` and `updated_since=` options sent
  parameters the API does not serve); `client.subscribers.list|iter(creator_id, skip=, take=)` and
  `client.media.list_assets|iter_assets(creator_id, skip=, take=, library=, kind=)` page by `skip` / `take` — their
  `cursor=` / `limit=` options are gone and their iterators are `OffsetPaginator` / `AsyncOffsetPaginator`.

[Unreleased]: https://github.com/evvahub/partner-sdk-python/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/evvahub/partner-sdk-python/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/evvahub/partner-sdk-python/releases/tag/v0.1.0
