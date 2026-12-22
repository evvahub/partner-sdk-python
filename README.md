# EVVA Partner SDK for Python

The official server-side Python SDK for the **EVVA Partner API**: an agency's backend, CRM or AI pipeline reads its
creators' conversations, answers them (text, media, pay-per-view), coordinates with the people in the agency, and
receives events over the durable event feed, realtime and webhooks.

**Documentation: https://developers.evvahub.com/sdks/python** · API reference:
https://developers.evvahub.com/api-reference

- Every operation the Partner API opens to integration applications, as a typed method
  (`client.operations.<snake_case(operationId)>`), and every event type of the event catalogue.
- Synchronous **and** asyncio clients (`httpx`), realtime over `websockets`, fully typed (`py.typed`).
- Handles token acquisition and renewal, retries of safe operations only, `Retry-After`, idempotency keys,
  pagination, streamed and multipart media uploads, realtime reconnect and resume, the durable feed's cursor, event
  deduplication and graceful shutdown.

## Installation

```sh
pip install evva-partner            # client secret
pip install "evva-partner[jwt]"     # private_key_jwt
```

Requirements: Python 3.11 or later (3.14 recommended — see [Supported Python versions](#supported-python-versions)).
Runtime dependencies: `httpx`, `websockets`; `cryptography` for `private_key_jwt` client authentication (the `jwt`
extra).

## Quickstart

You need an application's `client_id` and `client_secret` (or a registered public key) from the *Integrations* page
of the Partner Hub, and at least one creator who granted your application access. Keep them in environment variables
or a secret manager — never in code or committed files.

```python
import os

from evva_partner import ClientSecretBasic, EvvaPartnerClient

with EvvaPartnerClient(
    base_url=os.environ["EVVA_BASE_URL"],  # https://api.<your EVVA domain>
    auth=ClientSecretBasic(os.environ["EVVA_CLIENT_ID"], os.environ["EVVA_CLIENT_SECRET"]),
) as client:
    print(client.app.me())
    for account in client.accounts.list():
        creator_id = account["creatorId"]
        for conversation in client.conversations.iter(creator_id, take=50):
            print(creator_id, conversation["id"], conversation.get("lastMessageAt"))
```

Receive events and reply (more in [`examples/`](examples/)):

```python
import asyncio
import os

from evva_partner import AsyncEvvaPartnerClient, ClientSecretBasic, PartnerEventStream, SQLiteStore


async def main() -> None:
    store = SQLiteStore("evva-state.db")  # durable checkpoint + deduplication
    auth = ClientSecretBasic(os.environ["EVVA_CLIENT_ID"], os.environ["EVVA_CLIENT_SECRET"])
    async with AsyncEvvaPartnerClient(base_url=os.environ["EVVA_BASE_URL"], auth=auth) as client:

        async def on_event(event):
            if event.type == "message.received":
                await client.messages.send_text(
                    event.creator_id, event.conversation_id, "Got it!", idempotency_key=f"reply-{event.event_id}"
                )

        stream = PartnerEventStream(client, consumer_id="replier", handler=on_event, checkpoints=store, dedup=store)
        await stream.run()


asyncio.run(main())
```

## What the SDK does for you

| Concern | Behaviour |
|---|---|
| Authentication | OAuth 2.0 `client_credentials` with `ClientSecretBasic` (default), `ClientSecretPost` or `PrivateKeyJwt` (RS256/ES256; `iss = sub = client_id`, `aud` = the token URL, `exp` ≤ 5 min, random `jti`, `kid`). A fresh assertion per attempt. |
| Tokens | Cached; renewed *before* expiry (`refresh_margin`, default 60 s); one renewal at a time across threads and tasks; a `401` drops the token and the request is sent once more with a new one. Tokens are opaque — never parsed. `client.tokens.revoke()` at shutdown. |
| Retries | Only `GET`/`HEAD`/`OPTIONS` and mutations that carry an `Idempotency-Key`; on network errors, `408`, `429`, `500`, `502`, `503`, `504` and `409 IDEMPOTENCY_IN_PROGRESS`. `Retry-After` is a floor plus a small random jitter (a value above `max_retry_after`, default 60 s, raises instead of waiting); otherwise exponential backoff with full jitter. `RetryPolicy(max_attempts=…)`. |
| Idempotency | An operation whose API contract declares `Idempotency-Key` (sends, paid messages, bulk sends, mass messages, content, marketplace money actions, …) gets a UUID v4 key, reused by its retries; pass `idempotency_key=` when *your* operation can be re-issued after a crash (for example `f"reply-{event.event_id}"`) so the server recognises the repeat. A mutation without one (lease acquire/renew/release, handoff, mark-read, uploads, …) is attempted once and never retried. |
| Approvals | A sensitive operation (deletes, prices and financial commitments, blocks, reports, view-once, fulfilment, paid AI jobs) may answer `202 APPROVAL_REQUIRED`: nothing was done. The SDK raises `ApprovalRequiredError` (`approval_id`, `approval_status`, `reason`, `expires_at`) and never retries it. Once a person in the agency approved it (your application sees `approval.decided` on the event feed), send the SAME call again with `approval_id=` (header `Partner-Approval-Id`) and the same `idempotency_key`: the approval covers exactly that request and is used once. Some operations are gated as a whole, others only when a call sets certain fields (a price, view-once, an expiry); `contract.OPERATION_SPECS_BY_ID[op].approval` / `.approval_fields` say which. A refused re-send is an `ApiError` with `APPROVAL_MISMATCH`, `APPROVAL_DECLINED`, `APPROVAL_INVALID` (403) or `APPROVAL_PENDING`, `APPROVAL_EXPIRED`, `APPROVAL_CONSUMED` (409). |
| Rate limits | `RateLimitedError` (`429`) with `retry_after` and `level` — whose limit refused: `conversation`, `sender`, `creator`, `application`, `agency` or `platform`. Limits are temporary: the SDK waits and retries safe and keyed calls by itself; if you keep hitting them, slow your own loop down. |
| Errors | `AuthError` 401, `PermissionDeniedError` 403, `NotFoundError` 404, `ConflictError` 409 (`IdempotencyConflictError`, `LeaseHeldError`, `StaleFencingTokenError`, `ConversationAdvancedError`, `AutomationPausedError`; `reason` = `details.reason`), `CursorExpiredError` / `WebhooksMovedError` 410, `RateLimitedError` 429, `ServerError` 5xx, `BadRequestError`, `NetworkError`, `UploadError`, `LeaseLostError`, `RealtimeError`, `WebhookVerificationError`. API errors carry `status`, `code`, `message`, `details`, `request_id`. |
| Observability | `User-Agent: evva-partner-sdk-python/<version>`; one `X-Request-Id` (UUID) per logical call, reused by its retries, surfaced on errors. Logger `evva_partner`; nothing logged contains a secret, token, signature or presigned URL query. |
| Pagination | `list(...)` returns one `Page`; `iter(...)` walks every page; every paged operation also has `client.operations.iter_<name>` — cursor-paged (`cursor` / `before` / `after`, following `nextCursor` / `newer`) and offset-paged (`skip` + `take`) alike. |
| Media | `client.media.upload(creator_id, source, mime_type=…)`: create → PUT the bytes straight to storage (never through the API, never with your token) → finalize. `resumable=True` lets a large file use a multipart session. |
| Events | `FeedConsumer` / `AsyncFeedConsumer` (durable, at-least-once), `RealtimeClient` (low latency), `PartnerEventStream` (both, deduplicated), `WebhookHandler` / `AsyncWebhookHandler`. |

## Every operation: `client.operations`

Every operation the Partner API opens to applications is one typed method named `snake_case(operationId)` — path
parameters positional, the JSON body as `body` (a `TypedDict` from `evva_partner.schemas`), query parameters
keyword-only:

```python
asset = client.operations.get_media_asset(creator_id, media_asset_id)  # schemas.MediaAssetDetail
orders = client.operations.list_creator_orders(creator_id, take=50)  # schemas.SellerOrderPage
status = client.operations.get_message_status(creator_id, conversation_id, message_id)
for tag in client.operations.iter_list_media_tags(creator_id, q="beach"):  # every page
    print(tag["tagId"], tag["displayName"])
```

Each call uses the same transport as the helpers below: the cached token, `X-Request-Id`, the `Idempotency-Key`
rule above, retries of safe and keyed calls only and typed errors. `request_id=`, `timeout=` and `headers=` (extra
request headers for that call, e.g. `headers={"X-Creator-Id": creator_id}`) are accepted everywhere — the headers
the SDK sets itself (`Authorization`, `Idempotency-Key`, `Partner-Approval-Id`, `X-Request-Id`, `User-Agent`,
`Accept`, `Content-Type`, …) are refused there; operations that need action approval take `approval_id=`.
`aclient.operations` is the same surface, awaited.

## Helpers for the common flows

`client.app.me()` / `.capabilities()` · `client.accounts.list()` ·
`client.conversations.list|iter(creator_id, cursor=, take=)`, `.context(...)`, `.mark_read(...)` ·
`client.messages.list|iter_history(...)`, `.iter_after(..., cursor=)`, `.send_text(...)`, `.send_media(...)`, `.edit(...)`,
`.retract(...)`, `.status(...)` · `client.paid_messages.send(..., price_minor=500, media=[...])`, `.quote(...)` ·
`client.subscribers.list|iter(creator_id, skip=, take=)`, `client.fan_lists.list|get` ·
`client.buyer_interest.list|iter(creator_id, since=, signal=, cursor=, limit=)`, `.get(creator_id, buyer_ref, since=)`,
`.open_conversation(creator_id, buyer_ref)` ·
`client.media.list_assets|iter_assets(creator_id, skip=, take=, library=, kind=)`, `.upload(...)`, `.fetch_grant(..., role=)`, `.download(..., role=)` ·
`client.content.list|create|update|attach_media` · `client.profile.get|update` ·
`client.mass_messages.list|create|queue|cancel` ·
`client.automations.list|get|put|delete|history|get_ice_breaker|put_ice_breaker` ·
`client.leases.hold|get|acquire|renew|release|handoff|observe|token_for` ·
`client.events.list|get_checkpoint|save_checkpoint` · `client.bulk.send_messages([...])` (≤ 100) ·
`client.sandbox.simulate_interest(creator_id, signal, content_id=, conversation_id=)` ·
`client.waits.*` (below) · `client.request(method, path, ...)` for anything else.

A helper sends only the query parameters the API description declares for its operation: offset-paged lists
(subscribers, media assets, content, mass messages) take `skip` / `take` and their iterators advance `skip`;
cursor-paged ones take `cursor` (`before` for message history). Every other filter is on `client.operations`.

**Authorship.** An application declares how each message was written: `AI_AUTOMATED` (the default; scope
`write:messages:automated`) or, for a person writing through your CRM, `HUMAN_AUTHORED` / `AI_DRAFTED_HUMAN_SENT` with
`operator_ref=` — that person's opaque id, 1–64 printable characters (scope `write:messages:operator`). A malformed
declaration is refused before sending; a declaration the creator's consent does not cover is answered
`403 AUTHORSHIP_NOT_PERMITTED`. Either way the buyer sees an ordinary message from the creator.

```python
client.messages.send_text(creator_id, conversation_id, "On it!", authorship="HUMAN_AUTHORED", operator_ref="crm-op-17")
```

**Message status.** A message's status uses the API's own words: `receipt` — `sent`, `delivered`, `read` — and
`paid.purchased` for a sold pay-per-view message. `message_status_of(message)` folds them into one word; the events
`message.sent`, `message.delivered`, `message.read` and `ppv.purchased` carry the same words (`event.message_status`).
A buyer is named only by your application's own pseudonym (`buyerRef` / `senderBuyerRef`, `event.buyer_ref`): stable,
the same on every transport, never a global id.

**Buyer interest.** With the scope `read:buyer_interest` (never part of a creator's default consent) your application
sees which buyers showed interest in a creator — a signed-in profile view, a follow or unfollow, a like of a post or a
comment, a saved post, a comment — so it can reach out to them. `client.buyer_interest.iter(creator_id, since=…,
signal=…)` lists one summary per buyer (newest interest first, at most 30 days back, 7 by default), each with
`signals` (count and last time per signal), `isFollower`, `isSubscriber`, `conversationId` and `contact` — whether a
first conversation would be accepted now (`contact_refusal_of(summary)` reads the reason). `.get(creator_id,
buyer_ref)` adds a count per day and signal. The same buyers arrive as `buyer.interest` events
(`event.buyer_interest`: `signal`, `contentId`, `buyerRef`), named by the same `buyerRef`. Every instant is rounded
down to the start of its UTC hour, and a buyer who turned off sharing their activity is never shown.

```python
from evva_partner import ConflictError, RateLimitedError

for buyer in client.buyer_interest.iter(creator_id, signal="content_liked"):
    if buyer["conversationId"] is None and buyer["contact"]["eligible"]:
        try:
            opened = client.buyer_interest.open_conversation(creator_id, buyer["buyerRef"])
        except ConflictError as refused:  # 409 BUYER_NOT_CONTACTABLE, nothing opened
            print("not contactable:", refused.reason)  # e.g. PROMOTIONAL_OPT_OUT
            continue
        except RateLimitedError as limited:  # 429 COLD_CONTACT_LIMIT_REACHED: a daily first-contact limit
            print(limited.code, "- retry after", limited.retry_after, "s")
            break
        client.messages.send_text(creator_id, opened["conversationId"], "Thanks for the like!")
```

`open_conversation` (scopes `read:buyer_interest` and `write:messages`) opens the creator's first conversation with
a buyer whose last interest is recent (14 days by default) and sends nothing; the first message goes through every
rule of an ordinary send. An existing conversation comes back with `opened: False` and uses no daily limit. New
first contacts count against a daily limit per creator and one per agency; the call has no `Idempotency-Key`, so the
SDK attempts it once and never retries it. In the sandbox, `client.sandbox.simulate_interest(creator_id,
"content_liked", content_id=post_id)` records a synthetic `buyer.interest` (with `data.sandbox: true`).

**Conversation leases.** `with client.leases.hold(creator_id, conversation_id) as held:` (`async with` on the async
client) holds ONE conversation while your automation answers it — 60 s by default (15–300 s), renewed in the
background, released on exit.

**The fencing token is mandatory under a lease.** While a lease on a conversation is live, every write into it — a
send, a paid send, an AI fan-reply send, each bulk item, an edit, a retract, a reaction, a pin or an unpin — must
carry that lease's *current* fencing token, your own application's other instances included. The client attaches
it for you, through the helpers and `client.operations` alike (`evva_partner.contract.LEASE_FENCED_OPERATIONS`;
`leases.token_for` reads it; `client.request` sends exactly what you give it), and once the lease is lost it raises
`LeaseLostError` instead of sending without it — for a bulk send, before any item goes out. The platform's answers:

| Refusal | When | Error |
|---|---|---|
| `409 LEASE_HELD` | Another holder (staff included) leases the conversation, or a write came without the live lease's token; `retry_after` is the lease's time left, when given | `LeaseHeldError` |
| `409 STALE_FENCING_TOKEN` | The token is not the live lease's current one | `StaleFencingTokenError` |
| `409 AUTOMATION_PAUSED` | A staff member replied (pause window, `retry_after`), or a person has taken up a handoff (no `retry_after`, until staff hands it back) | `AutomationPausedError` |
| `400 INVALID_REQUEST` | A malformed token | `BadRequestError` |

A `409 LEASE_HELD` or `STALE_FENCING_TOKEN` answered to a write under the hold's token — a bulk item's result
included — means the lease is gone: the SDK marks the hold lost (`held.lost`, `held.lost_error`), refuses every later
write under it locally (`LeaseLostError`) and sends no release for it. Tokens are opaque: compared for equality only,
never by size.

A person always wins: their takeover or reply ends your lease (`lease.lost` — route events through
`client.leases.observe(event)`). While staff holds the conversation your edits, retracts, reactions and pins are
refused too. In a bulk
send a refused item is that item's result (`error.code`), not an exception; a broadcast skips a recipient whose
conversation staff holds (skip reason `CONVERSATION_HELD`). These refusals are never retried in a loop.
`handoff(..., reason="buyer_requested_human")` passes the conversation to a person.

## Events

### Durable feed

```python
from evva_partner import FeedConsumer, SQLiteStore, stop_on_signals

store = SQLiteStore("/var/lib/my-app/evva.db")
consumer = FeedConsumer(client, consumer_id="crm-sync", handler=handle, checkpoints=store, dedup=store,
                        on_cursor_expired=resync_from_rest)
stop_on_signals(consumer)  # SIGINT/SIGTERM -> finish the event in progress, save, return
consumer.run()
```

### Delivery guarantees and graceful shutdown

- **At-least-once.** An event can arrive more than once: after a crash or a restart, after a timeout, or once over
  realtime and again from the feed or a webhook. Deduplicate on `event.event_id` — the dedup store does it for you.
- **The dedup mark and the checkpoint are written after your handler returns**, never before. If your process dies
  while handling an event, the event is delivered again; if your handler raises, nothing is recorded and the event
  is redelivered (the feed consumer stops with the error; a webhook is answered `500` so it is retried).
- **Graceful shutdown.** Call `consumer.stop()` / `stream.stop()` (or `stop_on_signals`) and wait for `run()` to
  return: the event in progress finishes, its dedup mark and checkpoint are saved, then the consumer stops. Close
  clients (`with` / `async with`) and optionally `client.tokens.revoke()`.
- **Order.** The event feed delivers in one deterministic order — the same on every read, replay and consumer-group
  takeover. Webhooks promise no order (a retry or replay can arrive after a later event): deduplicate by `event_id`
  and read the feed where strict order matters. `occurred_at` is informational; never order events by it alone.
- `410 CURSOR_EXPIRED` (offline longer than the
  feed's retention, 7 days) calls `on_cursor_expired(error, cursor)`: re-read what you depend on, then return the
  cursor to continue from.

### Realtime

`RealtimeClient` speaks the platform's realtime protocol on `wss://api.<domain>/realtime` (the token travels in the
first frame, never in the URL). It acknowledges each event only after your handler returned, pings every 25 s,
reconnects with full-jitter backoff and resumes where it stopped: it presents the feed `cursor` of the last event it
handled, so a reconnect needs no catch-up; only `RESUME_REJECTED` hands over to the durable feed. A refused WebSocket
upgrade (for example `503` with `Retry-After` when realtime capacity is full) is retried after at least its
`Retry-After` — indefinitely by default, never treated as an authentication failure. After a `4401` close the client
reconnects once with a fresh token; if that fails too — for example because the application was revoked — it stops.
However it ends, `client.state` is `"stopped"` when `run()` returns or raises. `PartnerEventStream` combines realtime
and the feed: one handler, one dedup set, the feed polled every 60 s while realtime is healthy and at once whenever
realtime reports a possible gap; only the feed moves the checkpoint.

### Storage for checkpoints and deduplication

Implement two small interfaces over your own database to share state across instances:

```python
class CheckpointStore(Protocol):
    def load(self, consumer_id: str) -> str | None: ...
    def save(self, consumer_id: str, cursor: str) -> None: ...

class DedupStore(Protocol):
    def seen(self, event_id: str) -> bool: ...
    def remember(self, event_id: str, ttl_seconds: float) -> None: ...
```

`async def` versions are accepted by the async consumer and the stream. Shipped: `InMemoryCheckpointStore` /
`InMemoryDedupStore` — **not durable**, for tests and demos — and `SQLiteStore` (durable on one host).

## Polling — only for statuses without an event

Prefer the feed, realtime and webhooks. A few statuses have no event; poll them with backoff:

```python
client.waits.media_processing(creator_id, [asset_id])     # until ready / failed / unavailable
client.waits.ai_studio_image(creator_id, generation_ref)  # until SUCCEEDED / FAILED / CANCELLED / REFUSED
client.waits.ai_workflow_run(creator_id, run_ref)
client.waits.ai_automation_run(creator_id, run_ref)
client.waits.scheduled_content(creator_id, content_id)    # until the post left its scheduled draft
```

Full-jitter exponential backoff (1 s doubling up to 30 s, never below 0.5 s), at most `max_wait` seconds in all
(`PollTimeoutError` carries the last answer); a `429`/`503` waits at least its `Retry-After`. `wait_for` /
`async_wait_for` poll any read you pass. Financial events reach only applications whose creator consent includes
`read:revenue`.

## Webhooks

```python
from evva_partner import WebhookHandler  # AsyncWebhookHandler for asyncio frameworks

webhooks = WebhookHandler(
    [os.environ["EVVA_WEBHOOK_SECRET"]],  # add the previous secret during a rotation
    on_event=enqueue,  # keep it short; the answer waits for it
    dedup=store,  # the SAME durable DedupStore your feed consumer uses (e.g. SQLiteStore)
)
result = webhooks.handle(raw_body_bytes, request.headers)
return result.status  # 204 handled/duplicate · 401 signature · 400 payload · 500 retry me
```

- **Signatures.** Standard Webhooks over the **raw** body, secret `whsec_<base64>`, 5-minute timestamp tolerance.
  During a secret rotation EVVA signs with both secrets: configure both until the old one is retired.
- **`event_id` is the dedup key.** `webhook-id` equals the event's `eventId` — stable across retries and replays and
  equal to the id the feed and realtime carry. The handler records the event after `on_event` returned, answers a
  repeat `204`, and runs two simultaneous deliveries of one event one after the other.
- **At-least-once, with retries.** A delivery not answered 2xx is retried with exponential backoff (up to 12 attempts
  within 24 hours), then kept for replay. So a raising `on_event` answers `500`, a duplicate `204`.
- **Survives a restart.** [`examples/webhook_persistent_dedup.py`](examples/webhook_persistent_dedup.py) uses
  `SQLiteStore`: the dedup record is committed before the answer, so an event handled before a crash or a deploy is
  answered `204 duplicate` afterwards and `on_event` does not run twice.
- **One endpoint, every creator.** An endpoint receives the events of all creators your application may see; route on
  `event.creator_id`. Webhook endpoints are managed by agency staff in the Partner Hub.

## Production notes

- **Secrets.** Load client secrets, private keys and webhook secrets from a secret manager or the environment; never
  commit or log them. Prefer `PrivateKeyJwt`: the private key never leaves your host.
- **Clock.** Assertions and webhooks are time-checked (±5 minutes): keep hosts NTP-synchronised.
- **Durable state.** Use a durable `CheckpointStore`/`DedupStore` (SQLite on one host, or your database).
- **Several instances.** Do not run two consumers with the same `consumer_id` on one checkpoint without coordination;
  use the server's consumer groups (`client.events.get_checkpoint` / `save_checkpoint`) or shard by creator.
- **Idempotency.** Derive `idempotency_key` from the inbound event id so a redelivered event cannot produce a second
  reply.

## Supported Python versions

Python 3.11 or later; **3.14 is recommended**. A version is listed only after the full test suite, strict typing and
a dependency vulnerability audit passed on the newest patch release of that version:

| Python | Status | Tested on |
|---|---|---|
| 3.11 | supported | 3.11.18 |
| 3.12 | supported | 3.12.16 |
| 3.13 | supported | 3.13.18 |
| **3.14** | supported, recommended | 3.14.10 |

A Python version that is out of support upstream is not supported by the SDK.

## Versioning

The SDK follows [Semantic Versioning](https://semver.org/). During initial development (`0.y.z`) a breaking change
bumps the minor version: pin `~=0.y.0`. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Security

Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

## License

Apache License 2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).
