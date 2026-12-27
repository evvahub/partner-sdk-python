# Changelog

All notable changes to the EVVA Partner SDK for Python (`evva-partner`) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.1] - 2026-12-28

Listings whose images wait for review. Built from OpenAPI 1.6.0 and AsyncAPI 1.6.0 of the EVVA Partner API `v1`. Additive: nothing was removed
or changed, and 0.2.0 keeps working.

### Added

- `MarketplaceListingMediaReview`, `MarketplaceListingReviewedImage` and `MarketplaceListingPendingReview` in `evva_partner.schemas`, and four
  optional keys of `MarketplaceListing`: `hiddenFromBuyers`, `unavailable`, `pendingReview` and `mediaReview`.
  They say which images buyers do not see yet, which were not approved and why, and whether buyers see the listing at all.

The API now refuses some calls it used to accept. They reach you like any 409, with the code in the error:

- `MEDIA_IN_REVIEW`: a file that waits for review, now also in a message, a welcome message, an automation and an edit of a mass message.
  Send it again once it is approved.
- `UNDER_REVIEW`, `CONTENT_DELETE_HELD` and `MEDIA_DELETE_HELD`: a post, a listing or a file that can't be changed right now. Do not retry
  automatically.

See [what changed](https://developers.evvahub.com/changelog).

## [0.2.0] - 2026-12-22

Buyer interest. It targets version 1.5.0 of the Partner API (OpenAPI 1.5.0, AsyncAPI 1.6.0; `API-Version: v1`).
Additive: nothing existing changed its behaviour.

### Added

- `client.buyer_interest` / `aclient.buyer_interest` (scope `read:buyer_interest`): `list(creator_id, since=,
  signal=, cursor=, limit=)` — one `BuyerInterestSummary` per buyer who showed interest in the creator, newest first
  (`listBuyerInterest`; `since` takes an aware `datetime`, a `date` or the API's string, `limit` 1–100) — and
  `iter(...)`, which follows `nextCursor` through short and empty pages until it is `None`; `get(creator_id,
  buyer_ref, since=)` — one buyer's summary plus a count per UTC day and signal (`getBuyerInterest`);
  `open_conversation(creator_id, buyer_ref)` — opens the creator's first conversation with a recently interested
  buyer (`openBuyerConversation`, also `write:messages`; no `Idempotency-Key`, so attempted once and never retried).
- `client.sandbox.simulate_interest(creator_id, signal, content_id=, conversation_id=, idempotency_key=)`
  (`simulateSandboxInterest`): a synthetic fan shows interest; `content_id` is required for `content_liked` and
  `content_saved` (refused before a request).
- `client.operations.list_buyer_interest` / `iter_list_buyer_interest` / `get_buyer_interest` /
  `open_buyer_conversation` / `simulate_sandbox_interest` (generated), and the schemas `BuyerInterestPage`,
  `BuyerInterestSummary`, `BuyerInterestSignalCount`, `BuyerInterestContact`, `BuyerInterestDetail`,
  `BuyerInterestDay`, `BuyerConversationOpened`, `BuyerInterestSignal`, `BuyerContactRefusal`;
  `SandboxSimulateRequest` takes `signal` and `contentId`, `SandboxSimulationKind` adds `interest`.
- The `buyer.interest` event (`contract.EVENT_BUYER_INTEREST`, in `contract.EVENT_TYPES` and the manifest):
  `Event.buyer_interest` and `buyer_interest_of(type, data)` give its `data` typed as `BuyerInterestEventData`
  (`signal`, `contentId`, `buyerRef`, `sandbox`); the signal vocabulary is `contract.BUYER_INTEREST_SIGNALS`
  (`models.BuyerInterestSignal`; open — ignore a word you do not know).
- The scope `read:buyer_interest` (`contract.SCOPE_READ_BUYER_INTEREST`, in `contract.APPLICATION_SCOPES`).
- `ConflictError.reason` — `details.reason` of a 409: for `BUYER_NOT_CONTACTABLE`, why the buyer may not be contacted
  first, one of `contract.BUYER_CONTACT_REFUSALS` (`NO_RECENT_INTEREST`, `ACTIVITY_SHARING_OFF`, `BLOCKED`, `MUTED`,
  `PROMOTIONAL_OPT_OUT`; `models.BuyerContactRefusal`). A daily first-contact limit is a `RateLimitedError` with
  `code` `COLD_CONTACT_LIMIT_REACHED` and `retry_after`. Both keep the error kinds the four official SDKs share.
  `contact_refusal_of(summary)` reads a summary's `contact.reason`. The error codes `CODE_BUYER_NOT_CONTACTABLE`,
  `CODE_COLD_CONTACT_LIMIT_REACHED` and `CODE_CONTENT_NOT_FOUND` are in `contract`.

### Changed

- `Event.buyer_ref` is set on `subscriber.*` and `comment.*` events even when there is no conversation (the API
  now sends `data.buyerRef` there); webhook `data` keeps `contentId`.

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

[Unreleased]: https://github.com/evvahub/partner-sdk-python/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/evvahub/partner-sdk-python/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/evvahub/partner-sdk-python/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/evvahub/partner-sdk-python/releases/tag/v0.1.0
