# Generated from the OpenAPI and AsyncAPI documents of the EVVA Partner API. Do not edit.
"""The Partner API schemas as typed dictionaries — every schema an offered operation or event uses.

Generated from the Partner API OpenAPI document 1.6.0 and AsyncAPI document 1.6.0.

Names are the documents' own schema names; an inline object is
named after its parent and field (``DirectMessageLifetime``). Typing only: nothing is validated at
runtime, and within v1 the API is additive — a dict may carry keys a schema here does not list,
and an enum may gain values. A field outside ``required`` is ``NotRequired``; a nullable one is
``X | None``.
"""

from __future__ import annotations

import typing as _t


class ApplicationTokenRevocationRequest(_t.TypedDict):
    """RFC 7009 for an application token: `token` plus exactly one client authentication — HTTP Basic,
    `client_id` + `client_secret`, or `client_assertion_type` + `client_assertion`. `token_type_hint` is a
    hint only.
    """

    token: str
    token_type_hint: _t.NotRequired[str]
    client_id: _t.NotRequired[str]
    client_secret: _t.NotRequired[str]
    client_assertion_type: _t.NotRequired[
        _t.Literal["urn:ietf:params:oauth:client-assertion-type:jwt-bearer"]
    ]
    client_assertion: _t.NotRequired[str]


class ClientCredentialsTokenRequest(_t.TypedDict):
    """Authenticate with exactly one of HTTP Basic, `client_id` + `client_secret` in the body, or
    `client_assertion` (private_key_jwt). A recognised parameter sent twice, or in the URL query, is
    `invalid_request`.
    """

    grant_type: _t.Literal["client_credentials"]
    scope: _t.NotRequired[str]
    client_id: _t.NotRequired[str]
    client_secret: _t.NotRequired[str]
    client_assertion_type: _t.NotRequired[
        _t.Literal["urn:ietf:params:oauth:client-assertion-type:jwt-bearer"]
    ]
    client_assertion: _t.NotRequired[str]


class ApplicationTokenResponse(_t.TypedDict):
    """The token response. It never includes a `refresh_token` (RFC 6749, section 4.4.3)."""

    access_token: str
    token_type: _t.Literal["Bearer"]
    expires_in: int
    scope: str


class Capabilities(_t.TypedDict):
    """`GET /partner/v1/app/capabilities`."""

    apiVersion: _t.Literal["v1"]
    principal: _t.Literal["application"]
    operations: list[CapabilityOperation]
    creators: list[CapabilitiesCreatorsItem]
    deprecations: list[CapabilitiesDeprecationsItem]
    authentication: CapabilitiesAuthentication
    limits: ApplicationRateLimits


class CapabilityOperation(_t.TypedDict):
    operation: str
    method: _t.Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
    path: str
    scopes: list[ApplicationScope]
    creatorScoped: bool
    conditional: bool
    conditionalFields: _t.NotRequired[list[str]]


ApplicationScope: _t.TypeAlias = _t.Literal[
    "read:profile",
    "write:profile",
    "read:messages",
    "write:messages",
    "read:subscribers",
    "write:subscribers",
    "read:content",
    "write:content",
    "read:analytics",
    "read:mass_messages",
    "write:mass_messages",
    "read:ice_breaker",
    "write:ice_breaker",
    "write:paid_messages",
    "read:ai",
    "write:ai",
    "write:ai:voice",
    "read:automations",
    "write:automations",
    "write:automations:enable",
    "read:revenue",
    "write:messages:automated",
    "read:media",
    "read:buyer_context",
    "read:receipts",
    "read:marketplace",
    "write:marketplace",
    "money:marketplace",
    "read:orders",
    "write:orders",
    "write:orders:fulfilment",
    "write:messages:operator",
    "write:media",
    "delete:media",
    "money:media",
    "write:messages:view_once",
    "write:blocks",
    "write:reports",
    "read:notes",
    "write:notes",
    "read:subscribers:spend",
    "read:presence",
    "read:links",
    "write:links",
    "write:goals",
    "delete:content",
    "money:subscription",
    "money:storefront",
    "delete:storefront_link",
    "delete:comments",
    "read:buyer_interest",
]
#: The scopes an integration application may be allowed and granted. A grant never exceeds the creator's
#: consent link.


class CapabilitiesCreatorsItem(_t.TypedDict):
    creatorId: str
    scopes: list[ApplicationScope]
    operations: list[CapabilityOperation]


class CapabilitiesDeprecationsItem(_t.TypedDict):
    operation: str | None
    method: _t.Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
    path: str
    deprecatedAt: str
    sunsetAt: str | None
    replacement: str | None


class CapabilitiesAuthentication(_t.TypedDict):
    tokenEndpoint: str
    grantTypes: list[_t.Literal["client_credentials"]]
    clientAuthMethods: list[CapabilitiesAuthenticationClientAuthMethodsItem]
    assertionAlgorithms: list[PublicKeyAlgorithm]
    accessTokenTtlSeconds: int
    refreshTokens: _t.Literal[False]


CapabilitiesAuthenticationClientAuthMethodsItem: _t.TypeAlias = _t.Literal[
    "client_secret_basic",
    "client_secret_post",
    "private_key_jwt",
]


PublicKeyAlgorithm: _t.TypeAlias = _t.Literal["RS256", "ES256"]
#: RS256 or ES256 only. EdDSA is not accepted; the assertion verifier never accepted it.


class ApplicationRateLimits(_t.TypedDict):
    """The partner free-tier window an application is metered against — its own bucket
    (`app:<applicationId>`).
    """

    requestsPerWindow: int
    windowSeconds: int
    bucket: _t.Literal["application"]
    maxScopesPerToken: _t.NotRequired[int]


class ApplicationMe(_t.TypedDict):
    """`GET /partner/v1/app/me`."""

    application: ApplicationMeApplication
    agency: ApplicationMeAgency
    environment: ApplicationEnvironment
    scopes: list[ApplicationScope]
    rateLimits: ApplicationRateLimits


class ApplicationMeApplication(_t.TypedDict):
    id: str
    name: str
    clientId: str
    status: ApplicationStatus
    environment: ApplicationEnvironment
    allowedScopes: list[ApplicationScope]
    createdAt: str
    lastUsedAt: str | None


ApplicationStatus: _t.TypeAlias = _t.Literal["PENDING_REVIEW", "ACTIVE", "DISABLED", "REVOKED"]


ApplicationEnvironment: _t.TypeAlias = _t.Literal["LIVE", "SANDBOX"]


class ApplicationMeAgency(_t.TypedDict):
    id: str


class ListAccountsResponse(_t.TypedDict):
    items: list[Account]


class Account(_t.TypedDict):
    """A creator the application may act for, with the scopes it may exercise for them now."""

    creatorId: str
    handle: str
    displayName: str
    scopes: list[str]


class SandboxSimulateRequest(_t.TypedDict):
    conversationId: _t.NotRequired[str]
    messageId: _t.NotRequired[str]
    text: _t.NotRequired[str]
    signal: _t.NotRequired[BuyerInterestSignal]
    contentId: _t.NotRequired[str | None]


BuyerInterestSignal: _t.TypeAlias = _t.Literal[
    "profile_viewed",
    "followed",
    "unfollowed",
    "content_liked",
    "comment_liked",
    "content_saved",
    "creator_saved",
    "commented",
]
#: What the buyer did. Ignore a value you do not know: new signals can be added within v1.


class SandboxSimulation(_t.TypedDict):
    sandbox: _t.Literal[True]
    kind: SandboxSimulationKind
    sourceEvents: list[str]
    events: list[SandboxSimulationEventsItem]
    conversationId: str | None
    messageId: str | None


SandboxSimulationKind: _t.TypeAlias = _t.Literal[
    "message",
    "ppv-unlock",
    "tip",
    "subscription",
    "order",
    "interest",
]


class SandboxSimulationEventsItem(_t.TypedDict):
    type: str
    conversationId: str | None


class EventPage(_t.TypedDict):
    """`GET /partner/v1/events` — what the router answers (`{items, nextCursor, hasMore}`)."""

    items: list[IntegrationEvent]
    nextCursor: str
    hasMore: bool


class IntegrationEvent(_t.TypedDict):
    """The v1 event envelope: one shape for realtime, the durable event feed and webhooks. The feed (`GET
    /partner/v1/events`) and the realtime application channel `partner:application:<id>` serve it, and
    webhook delivery POSTs it. `correlationId` is always null today, because the flow id behind it is
    internal.
    """

    eventId: str
    type: IntegrationEventType
    schemaVersion: _t.Literal[1]
    occurredAt: str
    publishedAt: str
    applicationId: str
    agencyId: str
    creatorId: str | None
    conversationId: _t.NotRequired[str | None]
    correlationId: _t.NotRequired[str | None]
    cursor: str
    data: dict[str, _t.Any]


IntegrationEventType: _t.TypeAlias = _t.Literal[
    "conversation.created",
    "message.received",
    "message.sent",
    "message.read",
    "message.delivered",
    "ppv.purchased",
    "ppv.refunded",
    "subscriber.started",
    "subscriber.renewed",
    "subscriber.ended",
    "tip.received",
    "order.paid",
    "order.delivered",
    "order.accepted",
    "order.claim_opened",
    "order.claim_answered",
    "order.claim_resolved",
    "order.refund_requested",
    "order.refund_request_declined",
    "order.refunded",
    "marketplace.request.changed",
    "marketplace.match.changed",
    "marketplace.proposal.changed",
    "marketplace.deal.accepted",
    "content.published",
    "content.retracted",
    "content.removed",
    "content.review_decided",
    "comment.created",
    "comment.deleted",
    "media.quarantined",
    "media.released",
    "media.bytes_lost",
    "mass_message.delivered",
    "mass_message.failed",
    "automation.paused",
    "lease.lost",
    "lease.acquired",
    "handoff.requested",
    "handoff.completed",
    "automation.resumed",
    "grant.changed",
    "access.revoked",
    "approval.requested",
    "approval.decided",
    "webhook.endpoint_unreachable",
    "buyer.interest",
]
#: The v1 event types, shared by realtime, the event feed and webhooks. Some listed types are reserved:
#: nothing produces them yet, and they are never published.


FencingToken: _t.TypeAlias = str
#: A consumer-group member's fencing token: a positive integer, sent and returned as a decimal string. It is
#: opaque and specific to your application, so compare tokens only for equality, never by size. A takeover
#: issues a new one, and a renewal or a commit under a superseded one is refused with `409
#: STALE_FENCING_TOKEN`.


class EventCheckpointLease(_t.TypedDict):
    """`GET /partner/v1/events/checkpoints` — the member's lease and the group's committed position."""

    consumer: str
    cursor: str
    fencingToken: FencingToken
    leaseExpiresAt: str
    partitions: list[int]
    groupId: _t.NotRequired[str]


class EventCheckpointCommitRequest(_t.TypedDict):
    consumer: str
    cursor: str
    fencingToken: FencingToken


class EventCheckpointCommitted(_t.TypedDict):
    consumer: str
    leaseExpiresAt: str


class ConversationInboxPage(_t.TypedDict):
    total: int
    skip: int
    take: int
    nextCursor: str | None
    items: list[ConversationInboxRow]


class ConversationInboxRow(_t.TypedDict):
    id: str
    perspective: _t.Literal["CREATOR"]
    creator: None
    counterpart: ConversationInboxRowCounterpart
    lastMessageAt: str | None
    unreadCount: int
    archived: bool
    subscribed: bool | None
    lastMessage: ConversationInboxRowLastMessage | None


class ConversationInboxRowCounterpart(_t.TypedDict):
    label: str
    ref: str
    buyerRef: _t.NotRequired[str | None]


class ConversationInboxRowLastMessage(_t.TypedDict):
    bodyPreview: str
    senderRole: SenderRole
    createdAt: str
    attachments: ConversationInboxRowLastMessageAttachments


SenderRole: _t.TypeAlias = _t.Literal["USER", "CREATOR"]


class ConversationInboxRowLastMessageAttachments(_t.TypedDict):
    count: int
    kind: ConversationInboxRowLastMessageAttachmentsKind | None


ConversationInboxRowLastMessageAttachmentsKind: _t.TypeAlias = _t.Literal[
    "image",
    "video",
    "animation",
    "audio",
    "document",
    "mixed",
]


class ChatConversationPage(_t.TypedDict):
    total: int
    skip: int
    take: int
    nextCursor: str | None
    items: list[ChatConversationRow]


class ChatConversationRow(_t.TypedDict):
    id: str
    unreadCount: int
    messageCount: int
    lastMessageAt: str | None
    lastMessage: ChatConversationRowLastMessage | None
    counterpart: ChatConversationRowCounterpart
    isSubscriber: bool
    creatorEarningsCents: int
    tier: SpendTier


class ChatConversationRowLastMessage(_t.TypedDict):
    bodyPreview: str
    senderRole: SenderRole
    createdAt: str


class ChatConversationRowCounterpart(_t.TypedDict):
    label: str
    ref: str
    avatarUrl: str | None
    profileSlug: str | None


SpendTier: _t.TypeAlias = _t.Literal["NEW", "BRONZE", "SILVER", "GOLD"]


class BuyerContext(_t.TypedDict):
    """The default buyer context and nothing more. It never includes a name, avatar, profile slug, presence,
    amount, account id or email.
    """

    buyerRef: str | None
    label: str
    isSubscriber: bool
    tier: SpendTier


class MessagePage(_t.TypedDict):
    conversation: MessagePageConversation
    messages: list[DirectMessage]
    hasMore: bool
    nextCursor: str | None


class MessagePageConversation2(_t.TypedDict):
    id: str
    lastMessageAt: str | None
    pinnedMessage: _t.NotRequired[MessageQuote | None]
    buyerRef: _t.NotRequired[str | None]


class MessageQuote(_t.TypedDict):
    id: str
    senderRole: SenderRole
    preview: str
    hasMedia: bool
    retracted: bool


MessagePageConversation: _t.TypeAlias = "MessagePageConversation2 | None"
#: The thread, or null before its first message.


class DirectMessage(_t.TypedDict):
    id: str
    senderRole: SenderRole
    body: str | None
    createdAt: str
    kind: DirectMessageKind
    authorship: Authorship
    lifetime: DirectMessageLifetime | None
    media: list[MessageMedia]
    receipt: _t.Literal["sent", "delivered", "read"] | None
    editedAt: str | None
    revision: int
    replyTo: DirectMessageReplyTo | None
    reactions: list[DirectMessageReactionsItem]
    paid: PaidMessageTerms | None
    senderBuyerRef: _t.NotRequired[str | None]
    tip: DirectMessageTip | None


DirectMessageKind: _t.TypeAlias = _t.Literal[
    "UNRECORDED",
    "STANDARD",
    "PAID",
    "PAID_BROADCAST",
    "PAID_ICE_BREAKER",
    "TIP",
    "ICE_BREAKER",
    "BROADCAST",
    "AUTOMATED",
]


Authorship: _t.TypeAlias = _t.Literal[
    "UNRECORDED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
    "AI_GENERATED_APPROVED",
    "AI_AUTOMATED",
    "PLATFORM_AUTOMATED",
]


class DirectMessageLifetime(_t.TypedDict):
    viewOnce: bool
    opened: bool
    expiresAt: str | None


class MessageMedia(_t.TypedDict):
    mediaAssetId: str
    kind: str
    position: int
    available: bool
    durationLabel: str | None
    width: int | None
    height: int | None
    freeSample: bool
    caption: str | None
    displayName: str | None
    sizeBytes: int


class DirectMessageReplyTo(_t.TypedDict):
    id: str
    senderRole: SenderRole
    preview: str
    hasMedia: bool
    retracted: bool


class DirectMessageReactionsItem(_t.TypedDict):
    kind: str
    count: int
    mine: bool


class PaidMessageTerms(_t.TypedDict):
    priceMinor: str
    currency: str
    blurPreview: bool
    unlocked: bool
    offerExpiresAt: _t.NotRequired[str | None]
    orderRef: _t.NotRequired[str | None]
    purchased: _t.NotRequired[bool | None]


class DirectMessageTip(_t.TypedDict):
    amountMinor: str
    currency: str
    settled: bool
    payment: _t.NotRequired[_t.Literal["OPEN", "IN_FLIGHT", "CLOSED"]]


class SendMessageRequest(_t.TypedDict):
    """A message needs text or at least one attachment; it can be media-only, such as a GIF or a sticker."""

    body: _t.NotRequired[str | None]
    replyToMessageRef: _t.NotRequired[str]
    viewOnce: _t.NotRequired[bool]
    expiresAt: _t.NotRequired[str]
    templateRef: _t.NotRequired[str]
    attachments: _t.NotRequired[list[str]]
    authorship: _t.NotRequired[SendMessageRequestAuthorship]
    operatorRef: _t.NotRequired[str]
    expectedLastMessageId: _t.NotRequired[str]
    fencingToken: _t.NotRequired[str | int]
    automationRunId: _t.NotRequired[str]


SendMessageRequestAuthorship: _t.TypeAlias = _t.Literal[
    "AI_AUTOMATED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
]
#: REQUIRED for an application: `AI_AUTOMATED` needs `write:messages:automated`; `HUMAN_AUTHORED` /
#: `AI_DRAFTED_HUMAN_SENT` need `write:messages:operator` and `operatorRef`.


class MessageEnvelope(_t.TypedDict):
    message: DirectMessage


class PresenceResult(_t.TypedDict):
    presence: PresenceResultPresence | None


class PresenceResultPresence(_t.TypedDict):
    status: _t.Literal["ONLINE", "AWAY", "OFFLINE"]
    lastSeenAt: str | None
    observedAt: str


class MarkReadResult(_t.TypedDict):
    """An application's answer is `{id, lastMessageAt, unreadCount}` only (an acknowledgement that moves no
    watermark).
    """

    id: str
    lastMessageAt: str | None
    unreadCount: int


class BlockState(_t.TypedDict):
    blocked: bool
    blockedByYou: bool


class BlockChange(_t.TypedDict):
    blocked: bool
    changed: bool


class ConversationLinksPage(_t.TypedDict):
    items: list[ConversationLinksPageItemsItem]
    hasMore: bool
    nextCursor: str | None


class ConversationLinksPageItemsItem(_t.TypedDict):
    url: str
    messageRef: str
    senderRole: SenderRole
    createdAt: str


class ConversationMediaPage(_t.TypedDict):
    items: list[ConversationMediaPageItemsItem]
    hasMore: bool
    nextCursor: str | None


class ConversationMediaPageItemsItem(_t.TypedDict):
    mediaAssetId: str
    kind: str
    messageRef: str
    createdAt: str
    access: _t.Literal["PAID", "INCLUDED"]


class EditMessageRequest(_t.TypedDict):
    body: _t.NotRequired[str | None]
    expectedRevision: int
    fencingToken: _t.NotRequired[str | int]


class EditMessageResponse(_t.TypedDict):
    revision: int


class ToggleMessageReactionRequest(_t.TypedDict):
    kind: str
    fencingToken: _t.NotRequired[str | int]


class ToggleMessageReactionResponse(_t.TypedDict):
    reaction: ToggleMessageReactionResponseReaction


class ToggleMessageReactionResponseReaction(_t.TypedDict):
    messageRef: str
    action: _t.Literal["added", "switched", "removed"]
    kind: str | None


class ReportMessageRequest(_t.TypedDict):
    reason: str
    detail: _t.NotRequired[str]


class ReportMessageResponse(_t.TypedDict):
    report: ReportMessageResponseReport


class ReportMessageResponseReport(_t.TypedDict):
    submitted: bool


class MessageStatus(_t.TypedDict):
    messageId: str
    senderRole: SenderRole
    receipt: _t.Literal["sent", "delivered", "read"] | None
    paid: PaidMessageTerms | None


class MessageForwardPage(_t.TypedDict):
    conversation: MessagePageConversation
    messages: list[DirectMessage]
    newer: str | None


class MessageSearchPage(_t.TypedDict):
    items: list[MessageSearchPageItemsItem]
    hasMore: bool
    nextCursor: str | None


class MessageSearchPageItemsItem(_t.TypedDict):
    messageRef: str
    senderRole: SenderRole
    createdAt: str
    preview: str


class MessageWindow(_t.TypedDict):
    conversation: MessagePageConversation
    anchor: MessageWindowAnchor | None
    messages: list[DirectMessage]
    older: str | None
    newer: str | None


class MessageWindowAnchor(_t.TypedDict):
    messageRef: str


class FanLabel(_t.TypedDict):
    """The creator's label for a fan. In your application's answers, the fan is identified by `buyerRef`."""

    buyerRef: _t.NotRequired[str | None]
    nickname: str | None
    muted: bool


class SetConversationNicknameRequest(_t.TypedDict):
    nickname: _t.NotRequired[str | None]


class PinMessageRequest(_t.TypedDict):
    messageRef: str
    fencingToken: _t.NotRequired[str | int]


class SnoozeConversationRequest(_t.TypedDict):
    until: str


class ConversationFanFacets(_t.TypedDict):
    """The creator's private facts about the thread's fan, never disclosed to the fan. In your application's
    answers the fan is identified by `buyerRef`.
    """

    buyerRef: _t.NotRequired[str | None]
    nickname: str | None
    muted: bool
    pinned: bool
    vip: bool
    flagged: bool
    snoozedUntil: _t.NotRequired[str | None]


class ListPinnedConversationsResponse(_t.TypedDict):
    conversationIds: list[str]


class ListConversationPresenceResponse(_t.TypedDict):
    presence: dict[str, ListConversationPresenceResponsePresenceValue]


class ListConversationPresenceResponsePresenceValue(_t.TypedDict):
    status: str
    lastSeenAt: str | None
    observedAt: str


class GetConversationTriageResponse(_t.TypedDict):
    items: list[GetConversationTriageResponseItemsItem]


class GetConversationTriageResponseItemsItem(_t.TypedDict):
    conversationId: str
    pinned: bool
    vip: bool
    flagged: bool
    snoozedUntil: str | None


class GetUnreadCountResponse(_t.TypedDict):
    total: int
    conversations: int


class OpenFanConversationResponse(_t.TypedDict):
    conversationId: str


class ImportProviderAssetRequest(_t.TypedDict):
    provider: str
    providerAssetId: str


class ProviderAssetImportImport(_t.TypedDict):
    state: _t.Literal["imported", "in_progress"]
    mediaAssetId: _t.NotRequired[str]


class ProviderAssetSearchPage(_t.TypedDict):
    results: list[ProviderAssetSearchPageResultsItem]
    nextCursor: str | None


class ProviderAssetSearchPageResultsItem(_t.TypedDict):
    providerAssetId: str
    previewUrl: str
    width: int | None
    height: int | None
    title: str | None


class ListMessageTemplatesResponse(_t.TypedDict):
    items: list[MessageTemplate]


class MessageTemplate(_t.TypedDict):
    id: str
    name: str
    text: str
    useCount: int
    mediaAssetIds: list[str]
    offer: MessageTemplateOffer | None


class MessageTemplateOffer(_t.TypedDict):
    priceMinor: str
    currency: str
    blurPreview: bool


class MessageTemplateWrite(_t.TypedDict):
    name: str
    text: str
    attachments: _t.NotRequired[list[str]]
    unlockPrice: _t.NotRequired[MessageTemplateWriteUnlockPrice | None]


class MessageTemplateWriteUnlockPrice(_t.TypedDict):
    minor: str | int
    currency: str
    blurPreview: _t.NotRequired[bool]


class MessageTemplateEnvelope(_t.TypedDict):
    template: MessageTemplate


class SendPaidMessageRequest(_t.TypedDict):
    """The shared paid-message body of the SEND — exactly these fields; any other field is refused by name.
    `price` and at least one attachment are required.
    """

    price: SendPaidMessageRequestPrice
    attachments: list[SendPaidMessageRequestAttachmentsItem]
    body: _t.NotRequired[str]
    blurPreview: _t.NotRequired[bool]
    viewOnce: _t.NotRequired[bool]
    expiresAt: _t.NotRequired[str | None]
    expectedLastMessageId: _t.NotRequired[str]
    fencingToken: _t.NotRequired[str | int]
    automationRunId: _t.NotRequired[str]
    authorship: _t.NotRequired[SendPaidMessageRequestAuthorship]
    operatorRef: _t.NotRequired[str]


class SendPaidMessageRequestPrice(_t.TypedDict):
    minor: str
    currency: Currency


Currency: _t.TypeAlias = _t.Literal["USD"]


class SendPaidMessageRequestAttachmentsItem(_t.TypedDict):
    mediaAssetId: str
    caption: _t.NotRequired[str]
    freeSample: _t.NotRequired[bool]


SendPaidMessageRequestAuthorship: _t.TypeAlias = _t.Literal[
    "AI_AUTOMATED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
]
#: REQUIRED for an application: `AI_AUTOMATED` needs `write:messages:automated`; `HUMAN_AUTHORED` /
#: `AI_DRAFTED_HUMAN_SENT` need `write:messages:operator` and `operatorRef`.


class PaidMessageSendResult(_t.TypedDict):
    messageRef: str
    paid: PaidMessageTermsSent
    authorship: Authorship
    quote: PaidMessageQuote


class PaidMessageTermsSent(_t.TypedDict):
    priceMinor: str
    currency: str
    blurPreview: bool


class PaidMessageQuote(_t.TypedDict):
    price: PaidMessageQuotePrice
    alreadySold: list[str] | None
    economics: PpvEconomics | None


class PaidMessageQuotePrice(_t.TypedDict):
    minor: str
    currency: str


class PpvEconomics(_t.TypedDict):
    """PPV economics, computed by the platform's own allocator under the economic policy version in effect now
    (the one a checkout opened now would pin). They are informational: the attribution class is decided at
    purchase from the buyer's evidence, and the economics frozen when that order is placed are the
    authority.
    """

    authoritative: _t.Literal[False]
    currency: str
    buyerPriceMinor: str
    taxMinor: str
    taxTreatment: str
    policyVersionRef: str
    policyKey: str
    policyVersion: int
    processingFeeBearer: str
    byAttribution: list[PpvAttributionOutcome]


class PpvAttributionOutcome(_t.TypedDict):
    attributionClass: _t.Literal["CREATOR_ATTRIBUTED", "PLATFORM_ATTRIBUTED"]
    platformFeeMinor: str
    processingFeeMinor: str
    creatorNetMinor: str
    allocations: list[PpvAttributionOutcomeAllocationsItem]


class PpvAttributionOutcomeAllocationsItem(_t.TypedDict):
    partyType: str
    shareBps: int
    amountMinor: str


class PaidMessageQuoteRequest(_t.TypedDict):
    """The body of the two PPV quotes, `quotePaidMessage` and `quoteCreatorPaidPrice`. It accepts exactly the
    send's fields (`SendPaidMessageRequest` plus the coordination fields), so you quote the body you will
    send; any other field is refused by name with `400`.
    """

    price: PaidMessageQuoteRequestPrice
    attachments: _t.NotRequired[list[PaidMessageQuoteRequestAttachmentsItem]]
    body: _t.NotRequired[str]
    blurPreview: _t.NotRequired[bool]
    viewOnce: _t.NotRequired[bool]
    expiresAt: _t.NotRequired[str | None]
    expectedLastMessageId: _t.NotRequired[str]
    fencingToken: _t.NotRequired[str | int]
    takeover: _t.NotRequired[bool]
    automationRunId: _t.NotRequired[str]
    authorship: _t.NotRequired[PaidMessageQuoteRequestAuthorship]
    operatorRef: _t.NotRequired[str]


class PaidMessageQuoteRequestPrice(_t.TypedDict):
    minor: str
    currency: Currency


class PaidMessageQuoteRequestAttachmentsItem(_t.TypedDict):
    mediaAssetId: str
    caption: _t.NotRequired[str]
    freeSample: _t.NotRequired[bool]


PaidMessageQuoteRequestAuthorship: _t.TypeAlias = _t.Literal[
    "AI_AUTOMATED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
]


class PaidMessageQuoteEnvelope(_t.TypedDict):
    quote: PaidMessageQuote


class BulkMessagesRequest(_t.TypedDict):
    """Up to 100 sends. Each item is validated exactly as `SendMessageRequest` plus its target; an invalid
    item is that item's `400 INVALID_REQUEST`, never the batch's. Unknown fields are ignored.
    """

    items: list[BulkMessagesRequestItemsItem]


class BulkMessagesRequestItemsItem(_t.TypedDict):
    creatorId: str
    conversationId: str
    body: str
    attachments: _t.NotRequired[list[str]]
    viewOnce: _t.NotRequired[bool]
    expiresAt: _t.NotRequired[str]
    authorship: _t.NotRequired[Authorship]
    operatorRef: _t.NotRequired[str]
    fencingToken: _t.NotRequired[FencingToken]


class BulkMessagesResult(_t.TypedDict):
    items: list[BulkMessagesResultItemsItem]


class BulkMessagesResultItemsItem(_t.TypedDict):
    index: int
    status: int
    message: _t.NotRequired[DirectMessage]
    error: _t.NotRequired[Error]


class Error(_t.TypedDict):
    """The common error envelope. Branch on `code`; `error` is human-readable and may change."""

    code: str
    error: str
    details: _t.NotRequired[_t.Any]
    requestId: str | None


class HandoffRequest(_t.TypedDict):
    to: _t.NotRequired[_t.Literal["HUMAN", "APPLICATION"]]
    fencingToken: _t.NotRequired[str | int]
    reason: _t.NotRequired[str]


class HandoffResult(_t.TypedDict):
    conversationId: str
    status: _t.Literal["HANDED_TO_HUMAN", "HANDED_TO_APPLICATION"]
    to: _t.Literal["HUMAN", "APPLICATION"]
    applicationId: str | None


class ConversationCoordination(_t.TypedDict):
    conversationId: str
    lease: ConversationCoordinationLease | None
    automation: ConversationCoordinationAutomation
    handoff: ConversationCoordinationHandoff | None


class ConversationCoordinationLease(_t.TypedDict):
    holder: _t.Literal["APPLICATION", "STAFF"]
    heldByYou: bool
    applicationId: str | None
    expiresAt: str | None


class ConversationCoordinationAutomation(_t.TypedDict):
    paused: bool
    reason: _t.Literal["HANDED_TO_HUMAN", "HUMAN_REPLIED"] | None
    resumesAt: str | None
    pauseSeconds: int


class ConversationCoordinationHandoff(_t.TypedDict):
    to: _t.Literal["HUMAN", "APPLICATION"]
    applicationId: str | None
    requestedBy: _t.Literal["APPLICATION", "STAFF"]
    requestedAt: str
    reason: str | None


class LeaseRequest(_t.TypedDict):
    action: _t.Literal["acquire", "renew", "release"]
    fencingToken: _t.NotRequired[str | int]
    ttlSeconds: _t.NotRequired[int]
    takeover: _t.NotRequired[bool]


class ConversationLease(_t.TypedDict):
    conversationId: str
    fencingToken: str
    expiresAt: str
    holder: _t.Literal["APPLICATION", "STAFF"]
    heldByYou: _t.Literal[True]
    released: _t.Literal[False]


class ConversationLeaseReleased(_t.TypedDict):
    conversationId: str
    released: _t.Literal[True]


class MassMessageInsights(_t.TypedDict):
    range: _t.Literal["7d", "30d", "90d", "all"]
    window: MassMessageInsightsWindow
    campaigns: int
    delivered: int
    tracked: int
    opened: int
    openRate: float | None
    byCampaign: list[MassMessageInsightsByCampaignItem]
    measuredAs: _t.Literal["read_watermark"]


class MassMessageInsightsByCampaignItem(_t.TypedDict):
    massMessageId: str
    sentAt: str
    delivered: int
    tracked: int
    opened: int


class MassMessagePage(_t.TypedDict):
    total: int
    skip: int
    take: int
    nextCursor: _t.NotRequired[str | None]
    items: list[MassMessage]


class MassMessage(_t.TypedDict):
    """The creator's own campaign DTO."""

    id: str
    status: MassMessageStatus
    body: str
    segmentCriteria: SegmentCriteria | str
    mediaAssetIds: list[str]
    scheduledAt: str | None
    unlock: MassMessageUnlock | None
    recipientCount: int
    deliveredCount: int
    failedCount: int
    pausedAt: _t.NotRequired[str | None]
    pauseReason: _t.NotRequired[str | None]
    skippedCount: int
    earnings: MassMessageEarnings | None
    createdAt: str


MassMessageStatus: _t.TypeAlias = _t.Literal[
    "DRAFT",
    "QUEUED",
    "SENDING",
    "SENT",
    "PARTIALLY_FAILED",
    "CANCELLED",
    "PAUSED",
]
#: `PAUSED` — the integration application that queued the campaign lost its access (disabled or revoked,
#: braked by EVVA, a grant or the creator's consent revoked, the agency suspended, the creator's integrations
#: held, or a scope the send needs withdrawn). Every delivery asks the application's CURRENT access first; a
#: refused campaign sends nothing more (what was delivered stays delivered) and waits for the CREATOR to
#: resume or discard it. Re-enabling the application resumes nothing.


class SegmentCriteriaOption1(_t.TypedDict):
    type: SegmentCriteriaOption1Type


SegmentCriteriaOption1Type: _t.TypeAlias = _t.Literal[
    "ALL_CONVERSATIONS",
    "ALL_FOLLOWERS",
    "ALL_SUBSCRIBERS",
    "PAID_SUBSCRIBERS",
]


class SegmentCriteriaRecentConversations(_t.TypedDict):
    type: _t.Literal["RECENT_CONVERSATIONS"]
    activeWithinDays: int


class SegmentCriteriaSpenders(_t.TypedDict):
    type: _t.Literal["SPENDERS"]
    minSpendMinor: str


class SegmentCriteriaFanList(_t.TypedDict):
    type: _t.Literal["FAN_LIST"]
    listKey: str


SegmentCriteria: _t.TypeAlias = "SegmentCriteriaOption1 | SegmentCriteriaRecentConversations | SegmentCriteriaSpenders | SegmentCriteriaFanList"
#: The audience of a mass message. `ALL_SUBSCRIBERS` is accepted as an alias of `ALL_FOLLOWERS`.


class MassMessageUnlock(_t.TypedDict):
    priceMinor: str
    currency: str
    blurPreview: bool


class MassMessageEarnings(_t.TypedDict):
    purchases: int
    creatorMinor: str
    grossMinor: str
    currency: str | None


class CreateMassMessageRequest(_t.TypedDict):
    body: str
    segmentCriteria: _t.NotRequired[SegmentCriteria | str | None]
    attachments: _t.NotRequired[list[str]]
    mediaAssetIds: _t.NotRequired[list[str]]
    scheduledAt: _t.NotRequired[str | None]
    unlockPrice: _t.NotRequired[CreateMassMessageRequestUnlockPrice | None]
    blurPreview: _t.NotRequired[bool]
    authorship: _t.NotRequired[CreateMassMessageRequestAuthorship]
    operatorRef: _t.NotRequired[str]


class CreateMassMessageRequestUnlockPrice(_t.TypedDict):
    minor: str
    currency: Currency


CreateMassMessageRequestAuthorship: _t.TypeAlias = _t.Literal[
    "AI_AUTOMATED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
]
#: REQUIRED for an application: `AI_AUTOMATED` needs `write:messages:automated`; `HUMAN_AUTHORED` /
#: `AI_DRAFTED_HUMAN_SENT` need `write:messages:operator` and `operatorRef`. Internal provenance only — the
#: fan sees the creator's broadcast.


class MassMessageWriteEnvelope(_t.TypedDict):
    """The answer to creating or updating a mass message: the campaign and, for a priced campaign, the
    preliminary PPV quote.
    """

    massMessage: MassMessage
    quote: PaidMessageQuote | None


class MassMessageEnvelope(_t.TypedDict):
    massMessage: MassMessage


class UpdateMassMessageRequest(_t.TypedDict):
    """Replaces the whole campaign, as the creator's own update does: send every field every time. An omitted
    price makes the campaign free, and an omitted audience means "not chosen". Any other field is `400`.
    """

    body: str
    segmentCriteria: _t.NotRequired[SegmentCriteria | str | None]
    attachments: _t.NotRequired[list[str]]
    mediaAssetIds: _t.NotRequired[list[str]]
    scheduledAt: _t.NotRequired[str | None]
    unlockPrice: _t.NotRequired[UpdateMassMessageRequestUnlockPrice | None]
    price: _t.NotRequired[UpdateMassMessageRequestPrice | None]
    blurPreview: _t.NotRequired[bool]
    authorship: _t.NotRequired[UpdateMassMessageRequestAuthorship]
    operatorRef: _t.NotRequired[str]


class UpdateMassMessageRequestUnlockPrice(_t.TypedDict):
    minor: str
    currency: Currency


class UpdateMassMessageRequestPrice(_t.TypedDict):
    minor: _t.NotRequired[str]
    currency: _t.NotRequired[Currency]


UpdateMassMessageRequestAuthorship: _t.TypeAlias = _t.Literal[
    "AI_AUTOMATED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
]
#: REQUIRED for an application: `AI_AUTOMATED` needs `write:messages:automated`; `HUMAN_AUTHORED` /
#: `AI_DRAFTED_HUMAN_SENT` need `write:messages:operator` and `operatorRef`. Internal provenance only — the
#: fan sees the creator's broadcast.


class MassMessageOpens(_t.TypedDict):
    opened: int
    tracked: int


class QueueMassMessageRequest(_t.TypedDict):
    """Who presses send on the broadcast. REQUIRED for an application (its automation, or a live operator of
    its CRM).
    """

    authorship: _t.NotRequired[QueueMassMessageRequestAuthorship]
    operatorRef: _t.NotRequired[str]


QueueMassMessageRequestAuthorship: _t.TypeAlias = _t.Literal[
    "AI_AUTOMATED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
]
#: REQUIRED for an application: `AI_AUTOMATED` needs `write:messages:automated`; `HUMAN_AUTHORED` /
#: `AI_DRAFTED_HUMAN_SENT` need `write:messages:operator` and `operatorRef`. Internal provenance only — the
#: fan sees the creator's broadcast.


class IceBreakerEnvelope(_t.TypedDict):
    config: IceBreakerConfig | None


class IceBreakerConfig(_t.TypedDict):
    id: str
    enabled: bool
    pausedAt: _t.NotRequired[str | None]
    pauseReason: _t.NotRequired[str | None]
    body: str
    mediaAssetIds: list[str]
    delaySecondsAfterSubscription: int
    unlockPrice: _t.NotRequired[IceBreakerConfigUnlockPrice | None]
    createdAt: str
    updatedAt: str


class IceBreakerConfigUnlockPrice(_t.TypedDict):
    minor: str
    currency: str
    blurPreview: bool
    expiresAt: str | None


class UpsertIceBreakerRequest(_t.TypedDict):
    enabled: bool
    body: str
    delaySecondsAfterSubscription: _t.NotRequired[int]
    attachments: _t.NotRequired[list[str]]
    mediaAssetIds: _t.NotRequired[list[str]]
    unlockPrice: _t.NotRequired[UpsertIceBreakerRequestUnlockPrice | None]
    authorship: _t.NotRequired[UpsertIceBreakerRequestAuthorship]
    operatorRef: _t.NotRequired[str]


class UpsertIceBreakerRequestUnlockPrice(_t.TypedDict):
    minor: str
    currency: Currency
    blurPreview: _t.NotRequired[bool]
    expiresAt: _t.NotRequired[str | None]


UpsertIceBreakerRequestAuthorship: _t.TypeAlias = _t.Literal[
    "AI_AUTOMATED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
]
#: REQUIRED for an application: `AI_AUTOMATED` needs `write:messages:automated`; `HUMAN_AUTHORED` /
#: `AI_DRAFTED_HUMAN_SENT` need `write:messages:operator` and `operatorRef`. Internal (agency audit) only —
#: the fan sees the creator's own message.


class MessageAutomationList(_t.TypedDict):
    triggers: list[MessageAutomationTrigger]
    rules: list[MessageAutomationRule]


MessageAutomationTrigger: _t.TypeAlias = _t.Literal[
    "TIP_RECEIVED",
    "SUBSCRIPTION_ENDED",
    "FAN_WENT_QUIET",
    "UNLOCK_PURCHASED",
]


class MessageAutomationRule(_t.TypedDict):
    id: str
    trigger: MessageAutomationTrigger
    enabled: bool
    pausedAt: _t.NotRequired[str | None]
    pauseReason: _t.NotRequired[str | None]
    delaySeconds: int
    quietAfterDays: int | None
    body: str
    mediaAssetIds: list[str]
    unlockPrice: MessageAutomationRuleUnlockPrice | None
    stats: MessageAutomationRuleStats
    createdAt: str
    updatedAt: str


class MessageAutomationRuleUnlockPrice(_t.TypedDict):
    minor: str
    currency: str
    blurPreview: bool


class MessageAutomationRuleStats(_t.TypedDict):
    sent: int
    lastSentAt: str | None


class GetMessageAutomationResponse(_t.TypedDict):
    rule: MessageAutomationRule | None


class UpsertMessageAutomationRequest(_t.TypedDict):
    enabled: _t.NotRequired[bool]
    delaySeconds: _t.NotRequired[int]
    quietAfterDays: _t.NotRequired[int | None]
    body: str
    attachments: _t.NotRequired[list[str]]
    mediaAssetIds: _t.NotRequired[list[str]]
    unlockPrice: _t.NotRequired[UpsertMessageAutomationRequestUnlockPrice | None]
    blurPreview: _t.NotRequired[bool]
    authorship: _t.NotRequired[UpsertMessageAutomationRequestAuthorship]
    operatorRef: _t.NotRequired[str]


class UpsertMessageAutomationRequestUnlockPrice(_t.TypedDict):
    minor: str
    currency: Currency


UpsertMessageAutomationRequestAuthorship: _t.TypeAlias = _t.Literal[
    "AI_AUTOMATED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
]
#: REQUIRED for an application: `AI_AUTOMATED` needs `write:messages:automated`; `HUMAN_AUTHORED` /
#: `AI_DRAFTED_HUMAN_SENT` need `write:messages:operator` and `operatorRef`. Internal (agency audit) only —
#: the fan sees the creator's own message.


class UpsertMessageAutomationResponse(_t.TypedDict):
    rule: MessageAutomationRule


class DeleteMessageAutomationResponse(_t.TypedDict):
    deleted: _t.Literal[True]


class MessageAutomationHistory(_t.TypedDict):
    rule: MessageAutomationHistoryRule | None
    sends: list[MessageAutomationHistorySendsItem]


class MessageAutomationHistoryRule(_t.TypedDict):
    id: str
    trigger: MessageAutomationTrigger


class MessageAutomationHistorySendsItem(_t.TypedDict):
    id: str
    state: _t.Literal["PLANNED", "SENT", "SUPPRESSED", "FAILED"]
    suppressedReason: MessageAutomationHistorySendsItemSuppressedReason | None
    plannedAt: str
    sentAt: str | None


MessageAutomationHistorySendsItemSuppressedReason: _t.TypeAlias = _t.Literal[
    "MUTED",
    "OPTED_OUT",
    "RULE_DISABLED",
    "CONVERSATION_GONE",
    "FAN_REPLIED",
    "BLOCKED",
]


class BuyerInterestPage(_t.TypedDict):
    items: list[BuyerInterestSummary]
    nextCursor: str | None


class BuyerInterestSummary(_t.TypedDict):
    """One buyer's interest in the creator over the window. It never carries an account id, a handle, a
    display name or an email, and every instant is rounded down to the start of its UTC hour.
    """

    buyerRef: str | None
    fanRef: str | None
    firstSeenAt: str
    lastSeenAt: str
    signals: dict[str, BuyerInterestSignalCount]
    isFollower: bool
    isSubscriber: bool
    conversationId: str | None
    contact: BuyerInterestContact
    sandbox: _t.NotRequired[_t.Literal[True]]


class BuyerInterestSignalCount(_t.TypedDict):
    count: int
    lastAt: str


class BuyerInterestContact(_t.TypedDict):
    """Whether a first conversation with this buyer would be accepted now, and if not, why."""

    eligible: bool
    reason: BuyerContactRefusal | None


BuyerContactRefusal: _t.TypeAlias = _t.Literal[
    "NO_RECENT_INTEREST",
    "ACTIVITY_SHARING_OFF",
    "BLOCKED",
    "MUTED",
    "PROMOTIONAL_OPT_OUT",
]
#: Why a buyer may not be contacted first. The buyer's own choices are checked first, then the window.


class BuyerConversationOpened(_t.TypedDict):
    conversationId: str
    opened: bool
    coldContact: bool


class BuyerInterestDetail(_t.TypedDict):
    interest: BuyerInterestSummary
    days: list[BuyerInterestDay]


class BuyerInterestDay(_t.TypedDict):
    day: str
    signal: BuyerInterestSignal
    count: int
    lastAt: str


class ListConversationSpendResponse(_t.TypedDict):
    items: list[ListConversationSpendResponseItemsItem]


class ListConversationSpendResponseItemsItem(_t.TypedDict):
    conversationId: str
    lifetimeSpend: ListConversationSpendResponseItemsItemLifetimeSpend


class ListConversationSpendResponseItemsItemLifetimeSpend(_t.TypedDict):
    minor: str
    currency: str


class FanListIndex(_t.TypedDict):
    totalFans: int
    lists: list[FanListIndexListsItem]
    custom: list[CustomFanList]


class FanListIndexListsItem(_t.TypedDict):
    key: FanListKey
    memberCount: int


FanListKey: _t.TypeAlias = str
#: A catalogue list key, or the `cl-…` id of one of the creator's own lists. An unknown key, or another
#: creator's `cl-…` id, answers 404. Write operations take only a `cl-…` id, because a smart list is a rule
#: nobody renames or deletes.


class CustomFanList(_t.TypedDict):
    """One of the creator's own lists, exactly as the creator's studio carries it. Names no fan."""

    id: str
    name: str
    kind: _t.Literal["custom"]
    memberCount: int
    rule: str
    createdAt: str
    updatedAt: str


class FanListNameRequest(_t.TypedDict):
    name: str


class CustomFanListEnvelope(_t.TypedDict):
    list: CustomFanList


class FanListDetail(_t.TypedDict):
    listKey: FanListKey
    memberCount: int
    nextCursor: str | None
    items: list[FanListDetailItemsItem]


class FanListDetailItemsItem(_t.TypedDict):
    """In your application's answers, the fan is identified by `buyerRef` and `avatarUrl` is null."""

    buyerRef: _t.NotRequired[str | None]
    fanDisplayLabel: str
    avatarUrl: str | None
    profileSlug: str | None
    status: _t.Literal["subscriber", "ppv-only", "follower"]
    muted: bool
    vip: bool
    lastHeardFrom: str | None
    since: str


class FanRefsRequest(_t.TypedDict):
    """An application sends `buyerRefs` (its own pairwise pseudonyms) and is refused 400 for a `fanRefs` body.
    """

    fanRefs: _t.NotRequired[list[str]]
    buyerRefs: _t.NotRequired[list[str]]


class FanListMembersAdded(_t.TypedDict):
    list: CustomFanList
    added: int
    alreadyOnList: int


class FanListMembersRemoved(_t.TypedDict):
    list: CustomFanList
    removed: int


class FanPage(_t.TypedDict):
    items: list[Fan]
    nextCursor: str | None


class Fan(_t.TypedDict):
    """One fan in the creator's fan directory: the creator's own row, with personal data minimised. It never
    carries an email or an account id.
    """

    buyerRef: _t.NotRequired[str | None]
    nickname: str | None
    displayName: str | None
    profileSlug: None
    avatarUrl: str | None
    avatarMediaAssetId: None
    muted: bool
    mutedAt: str | None
    referencedAt: str
    lifetimeSpendMinor: str | None
    vip: bool | None


class FanEnvelope(_t.TypedDict):
    fan: Fan


class FanNicknameRequest(_t.TypedDict):
    nickname: _t.NotRequired[str | None]


class FanNoteList(_t.TypedDict):
    notes: list[FanNote]


class FanNote(_t.TypedDict):
    noteRef: str
    body: str
    createdAt: str
    updatedAt: str
    favourite: bool


class FanNoteRequest(_t.TypedDict):
    body: str


class FanNoteEnvelope(_t.TypedDict):
    note: FanNote


class FanCounts(_t.TypedDict):
    all: int
    muted: int


class FanPresenceResult(_t.TypedDict):
    presence: dict[str, FanPresenceResultPresenceValue]


class FanPresenceResultPresenceValue(_t.TypedDict):
    status: _t.Literal["ONLINE", "AWAY", "OFFLINE"]
    lastSeenAt: str | None
    observedAt: str


class TopFanList(_t.TypedDict):
    items: list[TopFan]


class TopFan(_t.TypedDict):
    """In your application's answers, the fan is identified by `buyerRef` and `avatarUrl` is null."""

    buyerRef: _t.NotRequired[str | None]
    displayName: str | None
    avatarUrl: str | None
    avatarMediaAssetId: None
    profileSlug: None
    lifetimeSpendMinor: str
    subscriber: bool
    relationship: _t.Literal["SUBSCRIBER", "FOLLOWER"] | None
    since: str | None


class SubscriberPage(_t.TypedDict):
    total: int
    skip: int
    take: int
    nextCursor: _t.NotRequired[str | None]
    items: list[Subscriber]


class Subscriber(_t.TypedDict):
    """One active subscriber. A row sent to your application carries your own `buyerRef`, an opaque
    `fanDisplayLabel` and an `avatarUrl` of `null`. It has no `creatorEarningsCents` or `orderCount`, and
    `tier` is `null` unless your application's effective access covers `read:subscribers:spend`.
    """

    buyerRef: _t.NotRequired[str | None]
    subscriptionId: str
    fanDisplayLabel: str
    avatarUrl: str | None
    profileSlug: str | None
    status: str
    subscribedAt: str
    conversationId: str | None
    messageCount: int
    lastMessageAt: str | None
    tier: SpendTier | None


MediaKind: _t.TypeAlias = _t.Literal["image", "video", "audio", "animation", "document"]


class MediaAssetPage(_t.TypedDict):
    """The ready, attachable slice of the Active library (no `library` parameter): each item is a `VaultAsset`
    — the same projection and preview rule as a vault shelf (additive since 1.x: the attach picker needs no
    shelf of its own); an application gets `previewUrl: null`.
    """

    total: int
    skip: int
    take: int
    nextCursor: _t.NotRequired[str | None]
    items: list[VaultAsset]


class VaultAsset(_t.TypedDict):
    mediaAssetId: str
    kind: MediaKind
    status: MediaStatus
    mimeType: str
    sizeBytes: str
    createdAt: str
    moderationState: ModerationState
    updatedAt: str
    lifecycleState: _t.Literal["ACTIVE", "ARCHIVED"]
    previewUrl: str | None
    previewPending: bool


MediaStatus: _t.TypeAlias = _t.Literal["uploaded", "processing", "ready", "failed", "quarantined"]


ModerationState: _t.TypeAlias = _t.Literal["PENDING_SCAN", "CLEARED", "FLAGGED", "BLOCKED"]


class VaultPage(_t.TypedDict):
    total: int
    skip: int
    take: int
    nextCursor: _t.NotRequired[str | None]
    library: _t.Literal["public", "private"]
    items: list[VaultAsset]


class MediaAssetDetail(_t.TypedDict):
    """An asset's detail in the creator's vault: ids and metadata only, never a key or a URL."""

    mediaAssetId: str
    kind: MediaKind
    status: MediaStatus
    moderationState: ModerationState
    mimeType: str
    sizeBytes: str
    createdAt: _t.NotRequired[str]
    updatedAt: _t.NotRequired[str]
    lifecycleState: str
    renditions: list[MediaAssetDetailRenditionsItem]
    hlsReady: bool
    usage: dict[str, int]
    processing: dict[str, _t.Any]
    askingPrice: MediaAskingPriceValue
    displayName: _t.NotRequired[str | None]
    width: _t.NotRequired[int | None]
    height: _t.NotRequired[int | None]
    placeholder: _t.NotRequired[dict[str, _t.Any] | None]


class MediaAssetDetailRenditionsItem(_t.TypedDict):
    role: str


class MediaAskingPriceValueObject(_t.TypedDict):
    minor: str
    currency: _t.Literal["USD"]


MediaAskingPriceValue: _t.TypeAlias = "MediaAskingPriceValueObject | None"


class AssetDeleted(_t.TypedDict):
    mediaAssetId: str
    deleted: _t.Literal[True]


class AssetLifecycleResult(_t.TypedDict):
    mediaAssetId: str
    lifecycleState: _t.Literal["ACTIVE", "ARCHIVED"]


class CreateMediaFetchGrantRequest(_t.TypedDict):
    role: str


class MediaFetchGrant(_t.TypedDict):
    mediaAssetId: str
    role: str
    mimeType: str
    sizeBytes: int
    url: str
    expiresAt: str


class CreateUploadRequest(_t.TypedDict):
    kind: UploadKind
    mimeType: str
    sizeBytes: int
    sha256: str
    library: _t.NotRequired[_t.Literal["public", "private"]]
    supportsResumable: _t.NotRequired[bool]


UploadKind: _t.TypeAlias = _t.Literal["image", "video", "audio", "document"]


class UploadSessionCreated(_t.TypedDict):
    uploadSession: UploadSessionCreatedUploadSession
    upload: UploadSessionCreatedUploadPut | UploadSessionCreatedUploadMultipart
    library: _t.Literal["public", "private"]


class UploadSessionCreatedUploadSession(_t.TypedDict):
    id: str
    kind: UploadKind
    mimeType: str
    sizeBytes: int
    expiresAt: str


class UploadSessionCreatedUploadPut(_t.TypedDict):
    method: _t.Literal["PUT"]
    url: str
    headers: dict[str, str]
    expiresInSec: int


class UploadSessionCreatedUploadMultipart(_t.TypedDict):
    """Only when the request declared `supportsResumable`. Sign parts with `signUploadParts`."""

    method: _t.Literal["MULTIPART"]
    partSizeBytes: int
    partCount: int
    maxConcurrency: int


class FinalizeUploadRequest(_t.TypedDict):
    library: _t.NotRequired[_t.Literal["public", "private"]]
    displayName: _t.NotRequired[str]


class FinalizedUpload(_t.TypedDict):
    asset: FinalizedUploadAsset
    replayed: bool


class FinalizedUploadAsset(_t.TypedDict):
    id: str
    kind: MediaKind
    mimeType: str
    sizeBytes: int
    status: MediaStatus
    createdAt: str
    displayName: _t.NotRequired[str | None]


class SignUploadPartsRequest(_t.TypedDict):
    partNumbers: list[int]


class SignedUploadParts(_t.TypedDict):
    parts: list[SignedUploadPartsPartsItem]


class SignedUploadPartsPartsItem(_t.TypedDict):
    partNumber: int
    url: str
    expiresInSec: int


class MediaAlbumPage(_t.TypedDict):
    items: list[MediaAlbum]
    nextCursor: _t.NotRequired[str | None]


class MediaAlbum(_t.TypedDict):
    albumId: str
    name: str
    description: str | None
    lifecycleState: _t.Literal["ACTIVE", "ARCHIVED"]
    assetCount: int
    createdAt: _t.NotRequired[str]
    updatedAt: _t.NotRequired[str]


class CreateMediaAlbumRequest(_t.TypedDict):
    name: str
    description: _t.NotRequired[str | None]


class UpdateMediaAlbumRequest(_t.TypedDict):
    name: _t.NotRequired[str]
    description: _t.NotRequired[str | None]


class MediaAlbumLifecycle(_t.TypedDict):
    albumId: str
    lifecycleState: _t.Literal["ACTIVE", "ARCHIVED"]


class MediaAlbumAssetPage(_t.TypedDict):
    items: list[dict[str, _t.Any]]
    nextCursor: _t.NotRequired[str | None]


class MediaAlbumMembership(_t.TypedDict):
    albumId: str
    mediaAssetId: str
    member: _t.Literal[True]


class MediaAssetAskingPriceRequest(_t.TypedDict):
    price: _t.NotRequired[MediaAskingPriceValue]


class MediaAssetAskingPrice(_t.TypedDict):
    mediaAssetId: str
    askingPrice: MediaAskingPriceValue


class MediaAssetMaturity(_t.TypedDict):
    mediaAssetId: str
    maturity: _t.Literal["ADULT", "NON_ADULT", "UNKNOWN"]
    source: str | None
    version: int
    classifiedAt: _t.NotRequired[str | None]


class MediaTagItems(_t.TypedDict):
    items: list[dict[str, _t.Any]]


class MediaTagAssignment(_t.TypedDict):
    mediaAssetId: str
    tagId: str
    assigned: _t.Literal[True]


class MediaAssetUsagePage(_t.TypedDict):
    items: list[dict[str, _t.Any]]
    nextCursor: _t.NotRequired[str | None]


class MediaAssetStatuses(_t.TypedDict):
    assets: list[MediaAssetStatusesAssetsItem]


class MediaAssetStatusesAssetsItem(_t.TypedDict):
    mediaAssetId: str
    state: str


class MediaStorage(_t.TypedDict):
    files: int
    usedBytes: str
    quotaBytes: float | None


class MediaTagPage(_t.TypedDict):
    items: list[MediaTag]
    nextCursor: _t.NotRequired[str | None]


class MediaTag(_t.TypedDict):
    tagId: str
    displayName: str
    assignmentCount: int
    createdAt: _t.NotRequired[str]


class MediaTagNameRequest(_t.TypedDict):
    displayName: str


class DeleteOwnContentCommentResponse(_t.TypedDict):
    changed: bool


ContentStatus: _t.TypeAlias = _t.Literal["DRAFT", "PUBLISHED", "ARCHIVED"]


ListContentReview: _t.TypeAlias = _t.Literal["IN_REVIEW", "REJECTED", "SUBMITTED", "NOT_SUBMITTED"]


class ContentPage(_t.TypedDict):
    total: int
    skip: int
    take: int
    nextCursor: _t.NotRequired[str | None]
    items: list[ContentPageItemsItem]


class ContentPageItemsItem(_t.TypedDict):
    id: str
    title: str | None
    priceCents: int
    currency: str
    status: ContentStatus
    createdAt: str
    scheduledAt: str | None
    publishBlockedReason: str | None
    maturity: _t.Literal["ADULT", "NON_ADULT", "UNKNOWN"]
    audience: ContentPageItemsItemAudience | None
    tags: list[str]
    review: ContentReview
    isGated: bool
    protectionLevel: _t.Literal["PUBLIC", "FREE_GATED", "PRICED_GATED"]


ContentPageItemsItemAudience: _t.TypeAlias = _t.Literal[
    "EVERYONE",
    "FOLLOWERS",
    "SUBSCRIBERS",
    "PAY_PER_VIEW",
]


class ContentReview2(_t.TypedDict):
    state: _t.Literal["IN_REVIEW", "APPROVED", "REJECTED"]
    submittedAt: str | None
    decidedAt: str | None
    rejection: ContentReview2Rejection | None


class ContentReview2Rejection(_t.TypedDict):
    reason: str
    note: str | None


ContentReview: _t.TypeAlias = "ContentReview2 | None"


class CreateContentRequest(_t.TypedDict):
    title: str
    teaser: _t.NotRequired[str | None]
    body: _t.NotRequired[str | None]
    priceCents: _t.NotRequired[int]
    isGated: _t.NotRequired[bool]
    currency: _t.NotRequired[Currency]
    status: _t.NotRequired[ContentStatus]
    attachments: _t.NotRequired[list[str]]
    maturity: _t.NotRequired[_t.Literal["ADULT", "NON_ADULT"] | None]
    audience: _t.NotRequired[CreateContentRequestAudience]
    tags: _t.NotRequired[list[str]]


CreateContentRequestAudience: _t.TypeAlias = _t.Literal[
    "EVERYONE",
    "FOLLOWERS",
    "SUBSCRIBERS",
    "PAY_PER_VIEW",
]
#: Omitted on create is derived from the price.


class ContentCreated(_t.TypedDict):
    item: ContentItem
    attachedMediaAssetIds: list[str]


class ContentItem(_t.TypedDict):
    id: str
    title: str | None
    priceCents: int
    currency: str
    status: ContentStatus
    createdAt: str
    scheduledAt: str | None
    publishBlockedReason: str | None
    maturity: _t.Literal["ADULT", "NON_ADULT", "UNKNOWN"]
    audience: ContentItemAudience | None
    tags: list[str]
    review: ContentReview
    teaser: str | None
    body: str | None
    publishedAt: str | None


ContentItemAudience: _t.TypeAlias = _t.Literal["EVERYONE", "FOLLOWERS", "SUBSCRIBERS", "PAY_PER_VIEW"]


class ContentItemEnvelope(_t.TypedDict):
    item: ContentItem


class UpdateContentRequest(_t.TypedDict):
    title: _t.NotRequired[str]
    teaser: _t.NotRequired[str | None]
    body: _t.NotRequired[str | None]
    priceCents: _t.NotRequired[int]
    currency: _t.NotRequired[Currency]
    status: _t.NotRequired[ContentStatus]
    maturity: _t.NotRequired[_t.Literal["ADULT", "NON_ADULT"] | None]
    audience: _t.NotRequired[UpdateContentRequestAudience]
    tags: _t.NotRequired[list[str]]


UpdateContentRequestAudience: _t.TypeAlias = _t.Literal[
    "EVERYONE",
    "FOLLOWERS",
    "SUBSCRIBERS",
    "PAY_PER_VIEW",
]
#: Omitted on create is derived from the price.


class DeleteContentResponse(_t.TypedDict):
    id: str


class ListContentAttachmentsResponse(_t.TypedDict):
    items: list[ContentAttachment]


class ContentAttachment(_t.TypedDict):
    mediaAssetId: str
    kind: MediaKind
    status: MediaStatus
    moderationState: str
    position: int
    isGated: bool
    attachedAt: str


class ContentAttachmentEnvelope(_t.TypedDict):
    attachment: ContentAttachment


class ReorderContentAttachmentsRequest(_t.TypedDict):
    mediaAssetIds: list[str]


class ReorderContentAttachmentsResponse(_t.TypedDict):
    items: list[ContentAttachment]


class ListContentCommentsResponse(_t.TypedDict):
    items: list[ContentComment]
    nextCursor: str | None


class ContentComment(_t.TypedDict):
    id: str
    authorBuyerRef: _t.NotRequired[str | None]
    author: ContentCommentAuthor | None
    mine: bool
    body: str
    createdAt: str


class ContentCommentAuthor(_t.TypedDict):
    """The author as the creator sees them, minus the global profileSlug (never served to partners)."""

    displayName: str | None
    avatarUrl: str | None
    avatarMediaAssetId: str | None


class ReplyToContentCommentRequest(_t.TypedDict):
    body: str


class ContentCommentWritten(_t.TypedDict):
    changed: bool
    comment: ContentComment | None


class RemoveContentCommentResponse(_t.TypedDict):
    changed: bool


class ScheduleContentRequest(_t.TypedDict):
    scheduledAt: str


class ScheduleContentResponse(_t.TypedDict):
    scheduledAt: str
    scheduleGeneration: int
    review: ContentReview


class ProfileEnvelope(_t.TypedDict):
    profile: ProfileEnvelopeProfile


class ProfileEnvelopeProfile(_t.TypedDict):
    creatorId: str
    handle: str
    displayName: str
    bio: str | None
    avatarUrl: str | None
    avatarMediaAssetId: str | None
    isActive: bool
    storefrontPublished: bool
    subscriberCount: int
    conversationCount: int
    photoCount: int
    videoCount: int
    paidOrderCount: int | None
    grossRevenueCents: int | None
    creatorEarningsCents: int | None
    otherCurrencyOrders: int | None
    presentation: ProfilePresentation | None


class ProfilePresentation(_t.TypedDict):
    """The delegable public fields as they stand (public media ids, never internal ones)."""

    coverMediaAssetId: str | None
    teaserMediaAssetId: str | None
    categories: list[str]
    messagingAudience: str
    customRequestsOpen: bool
    concurrentCommissions: int | None
    orderAudience: str


class UpdateProfileRequest(_t.TypedDict):
    displayName: _t.NotRequired[str]
    bio: _t.NotRequired[str | None]
    handle: _t.NotRequired[str]
    avatarUrl: _t.NotRequired[None]
    avatarMediaAssetId: _t.NotRequired[str | None]
    coverMediaAssetId: _t.NotRequired[str | None]
    teaserMediaAssetId: _t.NotRequired[str | None]
    categories: _t.NotRequired[list[str]]
    messagingAudience: _t.NotRequired[str]
    customRequestsOpen: _t.NotRequired[bool]
    concurrentCommissions: _t.NotRequired[int | None]
    orderAudience: _t.NotRequired[str]


class CreateSubscriptionPlanVersionRequest(_t.TypedDict):
    planRef: str
    priceMinor: str
    currency: str
    periodMonths: _t.Literal[1, 3, 6, 12]
    discountMinor: _t.NotRequired[str]
    trialDays: _t.NotRequired[int]
    introPriceMinor: _t.NotRequired[str]


class SetEarningsGoalRequest(_t.TypedDict):
    targetMinor: str
    currency: str
    periodStart: str
    periodEnd: str
    label: _t.NotRequired[str | None]


class MarketingLinkPage(_t.TypedDict):
    """One page of the creator's marketing links, newest first."""

    items: list[MarketingLink]
    nextBefore: str | None


class MarketingLink(_t.TypedDict):
    """One of the creator's marketing links."""

    ref: str
    principal: str
    name: str
    destination: str
    state: _t.Literal["draft", "active", "paused", "archived"]
    declaredChannel: MarketingLinkDeclaredChannel | None
    campaignRef: str | None
    utm: MarketingLinkUtm
    creativeName: str | None
    tdsLinkRef: str | None
    shareableUrl: str | None
    traffic: MarketingLinkTraffic | None
    outcomes: MarketingLinkOutcomes | None
    createdAt: str
    updatedAt: str


MarketingLinkDeclaredChannel: _t.TypeAlias = _t.Literal[
    "social",
    "email",
    "messaging",
    "search",
    "display",
    "video",
    "affiliate",
    "offline",
    "other",
]
#: Where the creator says the link is used. A statement, never changed to match the traffic.


class MarketingLinkUtm(_t.TypedDict):
    """The UTM values of the link. Each is `null` when not set."""

    source: str | None
    medium: str | None
    campaign: str | None
    content: str | None
    term: str | None


class MarketingLinkTraffic(_t.TypedDict):
    """Visits to the link over the 30 days before the request, or `null` when EVVA cannot report them. `null`
    never means "no traffic".
    """

    servedCount: int
    refusedCount: int
    windowFrom: str
    windowTo: str


class MarketingLinkOutcomes(_t.TypedDict):
    """What the link earned over the same period as `traffic`, counted from the orders credited to it, or
    `null` when EVVA cannot report it.
    """

    follows: int | None
    subscriptions: int
    revenue: MarketingLinkOutcomesRevenue | None
    windowFrom: str
    windowTo: str


class MarketingLinkOutcomesRevenue(_t.TypedDict):
    """The creator's share of the fully paid orders credited to the link, renewals and conversions included,
    after the platform's share and net of refunds and chargebacks. `null` unless your application's
    effective access to the creator covers `read:revenue`.
    """

    minor: str
    currency: str


class CreateMarketingLinkRequest(_t.TypedDict):
    name: str
    destination: str
    declaredChannel: _t.NotRequired[CreateMarketingLinkRequestDeclaredChannel | None]
    campaignRef: _t.NotRequired[str | None]
    utm: _t.NotRequired[CreateMarketingLinkRequestUtm]
    creativeName: _t.NotRequired[str | None]


CreateMarketingLinkRequestDeclaredChannel: _t.TypeAlias = _t.Literal[
    "social",
    "email",
    "messaging",
    "search",
    "display",
    "video",
    "affiliate",
    "offline",
    "other",
]


class CreateMarketingLinkRequestUtm(_t.TypedDict):
    source: _t.NotRequired[str | None]
    medium: _t.NotRequired[str | None]
    campaign: _t.NotRequired[str | None]
    content: _t.NotRequired[str | None]
    term: _t.NotRequired[str | None]


class MarketingLinkEnvelope(_t.TypedDict):
    """One marketing link."""

    link: MarketingLink


class UpdateMarketingLinkRequest(_t.TypedDict):
    name: _t.NotRequired[str]
    declaredChannel: _t.NotRequired[UpdateMarketingLinkRequestDeclaredChannel | None]
    creativeName: _t.NotRequired[str | None]
    state: _t.NotRequired[_t.Literal["draft", "active", "paused", "archived"]]


UpdateMarketingLinkRequestDeclaredChannel: _t.TypeAlias = _t.Literal[
    "social",
    "email",
    "messaging",
    "search",
    "display",
    "video",
    "affiliate",
    "offline",
    "other",
]


class OrderConversationPage(_t.TypedDict):
    items: list[OrderConversationRow]
    total: int
    skip: int
    take: int


class OrderConversationRow(_t.TypedDict):
    """An order conversation as the creator sees it: a generic label for the buyer, never their identity."""

    id: _t.NotRequired[str]
    kind: _t.NotRequired[_t.Literal["ORDER"]]
    orderRef: _t.NotRequired[str]
    status: _t.NotRequired[str]
    orderStatus: _t.NotRequired[str]
    perspective: _t.NotRequired[_t.Literal["CREATOR"]]
    unreadCount: _t.NotRequired[int]


class OkResult(_t.TypedDict):
    ok: _t.Literal[True]


class OrderCounterparts(_t.TypedDict):
    items: list[OrderCounterpartsItemsItem]


class OrderCounterpartsItemsItem(_t.TypedDict):
    orderRef: str
    buyerRef: _t.NotRequired[str | None]
    nickname: _t.NotRequired[str | None]
    displayName: _t.NotRequired[str | None]
    avatar: _t.NotRequired[OrderCounterpartsItemsItemAvatar | None]


class OrderCounterpartsItemsItemAvatar(_t.TypedDict):
    mediaAssetId: _t.NotRequired[str]
    width: _t.NotRequired[None]
    height: _t.NotRequired[None]


class SellerOrderPage(_t.TypedDict):
    orders: list[SellerOrderRow]
    total: int
    skip: int
    take: int


class SellerOrderRow(_t.TypedDict):
    """One sale as the creator sees it: the money (the creator's net), the status and whether the work is the
    creator's to do. There is no buyer object.
    """

    id: str
    fulfilment: _t.NotRequired[SellerOrderRowFulfilment | None]
    orderSource: str
    amountCents: int
    feeRatePercent: _t.NotRequired[float | None]
    platformFeeCents: _t.NotRequired[int | None]
    creatorAmountCents: _t.NotRequired[int | None]
    netReceipts: _t.NotRequired[dict[str, _t.Any] | None]
    status: str
    createdAt: str


class SellerOrderRowFulfilment(_t.TypedDict):
    subjectKind: _t.NotRequired[str]
    regime: _t.NotRequired[_t.Literal["AUTOMATIC", "SELLER_DELIVERED"]]
    deliveredAt: _t.NotRequired[str | None]
    acceptedAt: _t.NotRequired[str | None]
    autoReleaseAt: _t.NotRequired[str | None]
    subjectTitle: _t.NotRequired[str | None]


class SellerOrder(_t.TypedDict):
    """The creator's own detail of one sale, with `perspective: CREATOR`."""

    id: str
    fulfilment: _t.NotRequired[SellerOrderFulfilment | None]
    orderSource: str
    amountCents: int
    feeRatePercent: _t.NotRequired[float | None]
    platformFeeCents: _t.NotRequired[int | None]
    creatorAmountCents: _t.NotRequired[int | None]
    netReceipts: _t.NotRequired[dict[str, _t.Any] | None]
    status: str
    createdAt: str
    creatorId: _t.NotRequired[str | None]
    creator: _t.NotRequired[SellerOrderCreator | None]
    perspective: _t.NotRequired[_t.Literal["CREATOR"]]


class SellerOrderFulfilment(_t.TypedDict):
    subjectKind: _t.NotRequired[str]
    regime: _t.NotRequired[_t.Literal["AUTOMATIC", "SELLER_DELIVERED"]]
    deliveredAt: _t.NotRequired[str | None]
    acceptedAt: _t.NotRequired[str | None]
    autoReleaseAt: _t.NotRequired[str | None]
    subjectTitle: _t.NotRequired[str | None]


class SellerOrderCreator(_t.TypedDict):
    id: _t.NotRequired[str]
    handle: _t.NotRequired[str]
    displayName: _t.NotRequired[str]


class AcknowledgedResult(_t.TypedDict):
    acknowledged: _t.Literal[True]


OrderClaimsView: _t.TypeAlias = dict[str, _t.Any]
#: The claims view of one order, as `readClaims` returns it: what applies now, what applied before, and what
#: is left.


class ClaimResponseRequest(_t.TypedDict):
    verdict: _t.Literal["AGREED", "REFUSED"]
    response: str


class RecordedResult(_t.TypedDict):
    recorded: _t.Literal[True]


class DeliveryRequest(_t.TypedDict):
    mediaAssetIds: _t.NotRequired[list[str]]
    answersClaimRef: _t.NotRequired[str]


class DeliveryResult(_t.TypedDict):
    deliveredAt: str
    redeliveredAt: _t.NotRequired[str | None]


class PartnerOrderThread(_t.TypedDict):
    conversation: PartnerOrderThreadConversation | None
    order: PartnerOrderThreadOrder | None
    perspective: _t.Literal["CREATOR"]
    messages: list[PartnerOrderMessage]
    hasMore: bool


class PartnerOrderThreadConversation(_t.TypedDict):
    id: _t.NotRequired[str]
    status: _t.NotRequired[str]
    lastMessageAt: _t.NotRequired[str | None]


class PartnerOrderThreadOrder(_t.TypedDict):
    ref: _t.NotRequired[str]
    subjectKind: _t.NotRequired[str | None]
    status: _t.NotRequired[str]
    amountCents: _t.NotRequired[int]
    createdAt: _t.NotRequired[str]


class PartnerOrderMessage(_t.TypedDict):
    """An order message as the agency sees it: the ordinary message plus who sent it and how it was written.
    The buyer never sees these fields.
    """

    id: str
    senderRole: _t.Literal["BUYER", "CREATOR"]
    body: str
    createdAt: str
    source: _t.NotRequired[PartnerOrderMessageSource | None]
    authorship: _t.NotRequired[PartnerOrderMessageAuthorship]
    actorRef: _t.NotRequired[str | None]
    operatorRef: _t.NotRequired[str | None]


PartnerOrderMessageSource: _t.TypeAlias = _t.Literal[
    "CREATOR",
    "BUYER",
    "AGENCY_STAFF",
    "PARTNER_APPLICATION",
    "AI_AUTOMATION",
]
#: Who sent it, decided by EVVA; null for older messages.


PartnerOrderMessageAuthorship: _t.TypeAlias = _t.Literal[
    "UNRECORDED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
    "AI_GENERATED_APPROVED",
    "AI_AUTOMATED",
    "PLATFORM_AUTOMATED",
]


class PartnerOrderMessageRequest(_t.TypedDict):
    body: str
    authorship: _t.NotRequired[PartnerOrderMessageRequestAuthorship]
    operatorRef: _t.NotRequired[str]


PartnerOrderMessageRequestAuthorship: _t.TypeAlias = _t.Literal[
    "AI_AUTOMATED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
]
#: REQUIRED for an application.


class PartnerOrderMessageEnvelope(_t.TypedDict):
    message: PartnerOrderMessage


class RefundRequestQueue(_t.TypedDict):
    items: list[RefundRequest]
    approvalAvailable: bool


class RefundRequest(_t.TypedDict):
    """A buyer's refund request and its answer. There is no buyer object."""

    id: str
    orderId: str
    reason: str
    detail: _t.NotRequired[str | None]
    status: RefundRequestStatus
    declineReason: _t.NotRequired[str | None]
    amountCents: int
    subjectKind: _t.NotRequired[str | None]
    conversationRef: _t.NotRequired[str | None]
    refundPending: bool
    holdsAcceptance: _t.NotRequired[bool]
    createdAt: str
    decidedAt: _t.NotRequired[str | None]


RefundRequestStatus: _t.TypeAlias = _t.Literal["REQUESTED", "APPROVED", "DECLINED", "WITHDRAWN", "EXPIRED"]


class MarketplaceDealPage(_t.TypedDict):
    """One page of the deals in which the creator is the seller, newest first."""

    items: list[MarketplaceDeal]
    nextCursor: str | None


class MarketplaceDeal(_t.TypedDict):
    """One deal in which the creator is the seller: the agreement a negotiation reached. Nothing in it changes
    once it is recorded, and `terms` is a full copy of the accepted offer's terms.
    """

    dealRef: str
    proposalRef: str
    offerRef: str
    agreementVersion: str
    subject: MarketplaceNegotiationSubject
    buyerRef: str
    creatorRef: str
    state: _t.Literal["AGREED"]
    terms: MarketplaceListingTerms
    agreedBy: _t.Literal["BUYER", "CREATOR"]
    agreedAt: str
    createdAt: str
    updatedAt: str
    perspective: _t.Literal["CREATOR"]


class MarketplaceNegotiationSubject(_t.TypedDict):
    """What a negotiation, and the deal it became, is about, as it stood when the negotiation opened. It never
    changes.
    """

    kind: _t.Literal["LISTING", "CUSTOM_REQUEST"]
    ref: str
    version: str


class MarketplaceListingTerms(_t.TypedDict):
    price: MarketplaceMoney
    deliverable: MarketplaceListingTermsDeliverable
    revisions: MarketplaceListingTermsRevisions
    delivery: MarketplaceListingTermsDelivery
    cancellationPolicy: str | None


class MarketplaceMoney(_t.TypedDict):
    minor: str
    currency: str


class MarketplaceListingTermsDeliverable(_t.TypedDict):
    kind: MarketplaceListingTermsDeliverableKind
    quantity: int


MarketplaceListingTermsDeliverableKind: _t.TypeAlias = _t.Literal[
    "DIGITAL_CONTENT",
    "LIVE_SESSION",
    "SHOUTOUT",
    "LICENSE",
    "OTHER",
]


class MarketplaceListingTermsRevisions(_t.TypedDict):
    includedRevisions: int
    unlimited: bool


class MarketplaceListingTermsDelivery(_t.TypedDict):
    days: int


class RecordMarketplaceDealRequest(_t.TypedDict):
    proposalRef: str


MarketplaceDocument: _t.TypeAlias = dict[str, _t.Any]
#: The creator route's own answer, unchanged.


class MarketplaceListingPage(_t.TypedDict):
    items: list[MarketplaceListing]
    nextCursor: str | None


class MarketplaceListing(_t.TypedDict):
    listingRef: str
    creatorRef: str
    serviceKind: MarketplaceServiceKind
    state: _t.Literal["DRAFT", "PUBLISHED", "PAUSED", "ARCHIVED"]
    presentation: MarketplaceListingPresentation
    terms: MarketplaceListingTerms
    coverMediaAssetRef: str | None
    version: str
    publishedAt: _t.NotRequired[str | None]
    archivedAt: _t.NotRequired[str | None]
    createdAt: str
    updatedAt: str
    unavailable: _t.NotRequired[bool]
    hiddenFromBuyers: _t.NotRequired[bool]
    pendingReview: _t.NotRequired[MarketplaceListingPendingReview]
    mediaReview: _t.NotRequired[MarketplaceListingMediaReview]


MarketplaceServiceKind: _t.TypeAlias = _t.Literal[
    "CUSTOM_VIDEO",
    "PHOTO_SET",
    "VOICE_MESSAGE",
    "PERSONAL_MESSAGE",
    "VIDEO_CALL",
    "CUSTOM_SERVICE",
]


class MarketplaceListingPresentation(_t.TypedDict):
    title: str
    description: str
    buyerInstructions: str | None


class MarketplaceListingPendingReview(_t.TypedDict):
    """Only in the answer to a cover change whose image waits for review; `coverMediaAssetRef` is still the
    current one.
    """

    slot: _t.Literal["cover"]
    reviewId: str
    mediaAssetRef: str


class MarketplaceListingMediaReview(_t.TypedDict):
    """New images of the listing that wait for review or were not approved. Absent when there are none."""

    cover: MarketplaceListingReviewedImage | None
    samples: list[MarketplaceListingReviewedImage]
    hiddenFromBuyers: bool


class MarketplaceListingReviewedImage(_t.TypedDict):
    reviewId: str
    mediaAssetRef: str
    state: _t.Literal["PENDING", "REJECTED"]
    rejectionReason: str | None


class CreateMarketplaceListingRequest(_t.TypedDict):
    listingId: str
    serviceKind: MarketplaceServiceKind
    presentation: MarketplaceListingPresentation
    terms: MarketplaceListingTerms


class MarketplaceVersionRequest(_t.TypedDict):
    expectedVersion: str


class SetMarketplaceListingCoverRequest(_t.TypedDict):
    expectedVersion: str
    coverMediaAssetRef: str | None


class ReplaceMarketplaceListingOfferRequest(_t.TypedDict):
    expectedVersion: str
    packages: list[ReplaceMarketplaceListingOfferRequestPackagesItem]
    addons: list[ReplaceMarketplaceListingOfferRequestAddonsItem]


class ReplaceMarketplaceListingOfferRequestPackagesItem(_t.TypedDict):
    tier: str
    title: str
    description: str
    price: MarketplaceMoney
    delivery: ReplaceMarketplaceListingOfferRequestPackagesItemDelivery
    revisions: ReplaceMarketplaceListingOfferRequestPackagesItemRevisions


class ReplaceMarketplaceListingOfferRequestPackagesItemDelivery(_t.TypedDict):
    days: int


class ReplaceMarketplaceListingOfferRequestPackagesItemRevisions(_t.TypedDict):
    includedRevisions: int
    unlimited: bool


class ReplaceMarketplaceListingOfferRequestAddonsItem(_t.TypedDict):
    addonRef: str
    title: str
    price: MarketplaceMoney
    deliveryExtraDays: int
    revisionExtra: int


class UpdateMarketplaceListingPresentationRequest(_t.TypedDict):
    expectedVersion: str
    presentation: MarketplaceListingPresentation


class ReplaceMarketplaceListingSamplesRequest(_t.TypedDict):
    expectedVersion: str
    mediaAssetRefs: list[str]


class UpdateMarketplaceListingTermsRequest(_t.TypedDict):
    expectedVersion: str
    terms: MarketplaceListingTerms


class MarketplaceNegotiationPage(_t.TypedDict):
    """One page of the negotiations in which the creator is the seller, newest first."""

    items: list[MarketplaceNegotiation]
    nextCursor: str | None


class MarketplaceNegotiation(_t.TypedDict):
    """One negotiation in which the creator is the seller. It carries no terms and no price: those are on its
    offers, at `GET /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}/offers`.
    """

    proposalRef: str
    subject: MarketplaceNegotiationSubject
    buyerRef: str
    creatorRef: str
    state: _t.Literal["OPEN", "ACCEPTED", "DECLINED", "WITHDRAWN"]
    standingOfferRef: str
    acceptedOfferRef: str | None
    acceptedBy: _t.Literal["BUYER", "CREATOR"] | None
    acceptedAt: str | None
    concludedAt: str | None
    version: str
    createdAt: str
    updatedAt: str
    perspective: _t.Literal["CREATOR"]
    dealRef: str | None


class OpenMarketplaceNegotiationRequest(_t.TypedDict):
    proposalId: str
    subject: OpenMarketplaceNegotiationRequestSubject
    terms: MarketplaceListingTerms
    message: _t.NotRequired[str | None]


class OpenMarketplaceNegotiationRequestSubject(_t.TypedDict):
    kind: _t.Literal["CUSTOM_REQUEST"]
    ref: str


class MarketplaceNegotiationTransitionRequest(_t.TypedDict):
    expectedVersion: str
    expectedStandingOffer: str


class CounterMarketplaceNegotiationRequest(_t.TypedDict):
    expectedVersion: str
    expectedStandingOffer: str
    terms: MarketplaceListingTerms
    message: _t.NotRequired[str | None]


class MarketplaceCustomRequestPage(_t.TypedDict):
    """One page of the custom requests sent to the creator, newest first."""

    items: list[MarketplaceCustomRequest]
    nextCursor: str | None


class MarketplaceCustomRequest(_t.TypedDict):
    """One custom request a buyer sent to the creator. Only sent requests are listed, so `state` is `OPEN` or
    `CLOSED` and `openedAt` is always set.
    """

    requestRef: str
    buyerRef: str
    target: MarketplaceCustomRequestTarget
    state: _t.Literal["OPEN", "CLOSED"]
    presentation: MarketplaceCustomRequestPresentation
    requirements: MarketplaceCustomRequestRequirements
    version: str
    openedAt: str
    closedAt: str | None
    closedBy: _t.Literal["BUYER", "CREATOR"] | None
    createdAt: str
    updatedAt: str
    agreement: MarketplaceCustomRequestAgreement | None


class MarketplaceCustomRequestTarget(_t.TypedDict):
    """Who the request is addressed to. In the inbox, always a `DIRECT` request to this creator."""

    scope: _t.Literal["DIRECT"]
    creator: str


class MarketplaceCustomRequestPresentation(_t.TypedDict):
    """The buyer's own words."""

    title: str
    brief: str


class MarketplaceCustomRequestRequirements(_t.TypedDict):
    """What the buyer asks for."""

    deliverable: MarketplaceCustomRequestRequirementsDeliverable
    delivery: MarketplaceCustomRequestRequirementsDelivery
    budgetMax: MarketplaceMoney | None


class MarketplaceCustomRequestRequirementsDeliverable(_t.TypedDict):
    """The work asked for."""

    kind: MarketplaceCustomRequestRequirementsDeliverableKind
    quantity: int


MarketplaceCustomRequestRequirementsDeliverableKind: _t.TypeAlias = _t.Literal[
    "DIGITAL_CONTENT",
    "LIVE_SESSION",
    "SHOUTOUT",
    "LICENSE",
    "OTHER",
]
#: The kind of work.


class MarketplaceCustomRequestRequirementsDelivery(_t.TypedDict):
    """The delivery window the buyer asks for."""

    days: int


class MarketplaceCustomRequestAgreement(_t.TypedDict):
    """The agreement the request reached, or `null`. A `CLOSED` request with an agreement was agreed, not
    closed by the buyer.
    """

    proposalRef: str
    dealRef: str | None


class MarketplaceInboxRequest(_t.TypedDict):
    """One custom request a buyer sent to the creator, as `getMarketplaceInboxRequest` answers it. It does not
    name the buyer.
    """

    requestRef: str
    target: MarketplaceInboxRequestTarget
    state: _t.Literal["OPEN", "CLOSED"]
    presentation: MarketplaceInboxRequestPresentation
    requirements: MarketplaceInboxRequestRequirements
    version: str
    openedAt: str
    closedAt: str | None
    closedBy: _t.Literal["BUYER", "CREATOR"] | None
    createdAt: str
    updatedAt: str
    agreement: MarketplaceInboxRequestAgreement | None


class MarketplaceInboxRequestTarget(_t.TypedDict):
    """Who the request is addressed to. In the inbox, always a `DIRECT` request to this creator."""

    scope: _t.Literal["DIRECT"]
    creator: str


class MarketplaceInboxRequestPresentation(_t.TypedDict):
    """The buyer's own words."""

    title: str
    brief: str


class MarketplaceInboxRequestRequirements(_t.TypedDict):
    """What the buyer asks for."""

    deliverable: MarketplaceInboxRequestRequirementsDeliverable
    delivery: MarketplaceInboxRequestRequirementsDelivery
    budgetMax: MarketplaceMoney | None


class MarketplaceInboxRequestRequirementsDeliverable(_t.TypedDict):
    """The work asked for."""

    kind: MarketplaceInboxRequestRequirementsDeliverableKind
    quantity: int


MarketplaceInboxRequestRequirementsDeliverableKind: _t.TypeAlias = _t.Literal[
    "DIGITAL_CONTENT",
    "LIVE_SESSION",
    "SHOUTOUT",
    "LICENSE",
    "OTHER",
]
#: The kind of work.


class MarketplaceInboxRequestRequirementsDelivery(_t.TypedDict):
    """The delivery window the buyer asks for."""

    days: int


class MarketplaceInboxRequestAgreement(_t.TypedDict):
    """The agreement the request reached, or `null`. A `CLOSED` request with an agreement was agreed, not
    closed by the buyer.
    """

    proposalRef: str
    dealRef: str | None


MarketplaceEmptyRequest: _t.TypeAlias = dict[str, _t.Any]
#: An answer carries no data — the decision is in the path.


class AiItems(_t.TypedDict):
    items: list[AiOpaqueObject]


AiOpaqueObject: _t.TypeAlias = dict[str, _t.Any]
#: The object the creator-facing API returns for this resource, unchanged.


class AiAutomationCreateRequest(_t.TypedDict):
    name: str
    definition: dict[str, _t.Any]


class AiAutomation(_t.TypedDict):
    """An AI automation."""

    automationRef: str
    name: _t.NotRequired[str]
    enabled: _t.NotRequired[bool]
    paused: _t.NotRequired[bool]


class AiAutomationRevisionRequest(_t.TypedDict):
    definition: dict[str, _t.Any]
    approve: _t.NotRequired[bool]


class AiAutomationRunRequest(_t.TypedDict):
    dryRun: _t.NotRequired[bool]


class AiAutomationStateRequest(_t.TypedDict):
    enabled: _t.NotRequired[bool]
    paused: _t.NotRequired[bool]


AiAutomationCapabilities: _t.TypeAlias = dict[str, _t.Any]
#: The triggers, audiences and actions this build of EVVA implements.


class AiCopilotProposalApproveRequest(_t.TypedDict):
    """Read only when the proposal sends a fan message (`send_fan_message`): declare the message's
    `authorship`, as on any send. A person's authorship also needs `operatorRef`. Any other proposal takes
    an empty body.
    """

    authorship: _t.NotRequired[AiCopilotProposalApproveRequestAuthorship]
    operatorRef: _t.NotRequired[str]


AiCopilotProposalApproveRequestAuthorship: _t.TypeAlias = _t.Literal[
    "AI_AUTOMATED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
]
#: Required for an application approving `send_fan_message`.


class AiCopilotProposalDecision(_t.TypedDict):
    proposal: AiCopilotProposalDecisionProposal
    alreadyDecided: bool


class AiCopilotProposalDecisionProposal(_t.TypedDict):
    ref: _t.NotRequired[str]
    state: _t.NotRequired[str]


class AiCopilotTurnRequest(_t.TypedDict):
    conversationRef: _t.NotRequired[str]
    prompt: str
    maturity: _t.NotRequired[AiMaturity]


AiMaturity: _t.TypeAlias = _t.Literal["NON_ADULT", "ADULT", "UNKNOWN"]
#: Declared by the caller; ABSENT means UNKNOWN (routed only to models that accept unclassified input).


class AiCopilotTurnEnvelope(_t.TypedDict):
    turn: dict[str, _t.Any]


class AiVoiceRequest(_t.TypedDict):
    script: str
    subject: _t.NotRequired[_t.Literal["GENERIC", "CREATOR"]]
    intent: _t.NotRequired[_t.Literal["SPEAK", "CLONE"]]
    maturity: _t.NotRequired[AiMaturity]


class AiVoiceAccepted(_t.TypedDict):
    voice: AiVoiceAcceptedVoice


class AiVoiceAcceptedVoice(_t.TypedDict):
    generationRef: str


class AiFanReplySendRequest(_t.TypedDict):
    conversationRef: str
    body: str
    attachmentRefs: _t.NotRequired[list[str]]
    humanComposed: _t.NotRequired[bool]
    authorship: _t.NotRequired[AiFanReplySendRequestAuthorship]
    operatorRef: _t.NotRequired[str]
    expectedLastMessageId: _t.NotRequired[str]
    fencingToken: _t.NotRequired[str | int]
    takeover: _t.NotRequired[bool]
    automationRunId: _t.NotRequired[str]


AiFanReplySendRequestAuthorship: _t.TypeAlias = _t.Literal[
    "AI_AUTOMATED",
    "HUMAN_AUTHORED",
    "AI_DRAFTED_HUMAN_SENT",
]
#: REQUIRED for an application (its own scope within the creator's consent).


class AiFanReplySent(_t.TypedDict):
    message: AiFanReplySentMessage
    alreadySent: bool


class AiFanReplySentMessage(_t.TypedDict):
    ref: str


class AiFanReplySuggestionRequest(_t.TypedDict):
    conversationRef: str
    intent: _t.NotRequired[str]
    maturity: _t.NotRequired[AiMaturity]


class AiFanReplySuggestionAccepted(_t.TypedDict):
    suggestion: AiFanReplySuggestionAcceptedSuggestion


class AiFanReplySuggestionAcceptedSuggestion(_t.TypedDict):
    generationRef: str


class AiFanReplySuggestion(_t.TypedDict):
    suggestion: AiFanReplySuggestionSuggestion


class AiFanReplySuggestionSuggestion(_t.TypedDict):
    state: _t.Literal["PENDING", "READY", "FAILED"]
    text: _t.NotRequired[str]
    failure: _t.NotRequired[AiFanReplySuggestionSuggestionFailure]


class AiFanReplySuggestionSuggestionFailure(_t.TypedDict):
    code: _t.NotRequired[str]
    message: _t.NotRequired[str]


class AiIdentityMinimalEnvelope(_t.TypedDict):
    identity: AiIdentityMinimalEnvelopeIdentity


class AiIdentityMinimalEnvelopeIdentity(_t.TypedDict):
    permissions: AiIdentityMinimalEnvelopeIdentityPermissions
    likenessConsented: bool
    voiceConsented: bool
    registeredIdentityRoles: list[str]
    observedAt: str


class AiIdentityMinimalEnvelopeIdentityPermissions(_t.TypedDict):
    generateText: _t.NotRequired[bool]
    generateImages: _t.NotRequired[bool]
    generateVideo: _t.NotRequired[bool]
    generateVoice: _t.NotRequired[bool]
    allowIdentityUse: _t.NotRequired[bool]
    allowTraining: _t.NotRequired[bool]
    adultContentGeneration: _t.NotRequired[bool]
    adultIdentityUse: _t.NotRequired[bool]
    autonomousActions: _t.NotRequired[bool]


class AiStudioImageRequest(_t.TypedDict):
    """Strict — an unknown key (a consent flag, a model, a seed) is 400, never silently dropped."""

    prompt: str
    maturity: _t.NotRequired[AiMaturity]
    options: _t.NotRequired[AiStudioImageOptions]
    jurisdiction: _t.NotRequired[str]


class AiStudioImageOptions(_t.TypedDict):
    aspectRatio: _t.NotRequired[_t.Literal["1:1", "4:5", "3:2", "2:3", "16:9", "9:16"]]
    quality: _t.NotRequired[_t.Literal["AUTO", "DRAFT", "STANDARD", "PREMIUM"]]
    look: _t.NotRequired[AiStudioImageOptionsLook]
    outputCount: _t.NotRequired[int]
    outputFormat: _t.NotRequired[_t.Literal["png", "jpeg", "webp"]]
    subject: _t.NotRequired[_t.Literal["GENERIC", "CREATOR"]]
    avoid: _t.NotRequired[str]
    commercialUse: _t.NotRequired[bool]


AiStudioImageOptionsLook: _t.TypeAlias = _t.Literal[
    "NATURAL",
    "EDITORIAL",
    "CINEMATIC",
    "ILLUSTRATION",
    "PRODUCT",
]


class AiGenerationEnvelope(_t.TypedDict):
    generation: AiStudioImage


class AiStudioImage(_t.TypedDict):
    """A studio image. No provider, model or routing evidence is ever included."""

    ref: str
    state: str
    origin: _t.NotRequired[str]
    parentRef: _t.NotRequired[str | None]
    rootRef: _t.NotRequired[str | None]


class AiStudioCancelResult(_t.TypedDict):
    outcome: _t.Literal["CANCELLED", "CANCELLATION_REQUESTED"]
    generation: _t.NotRequired[AiStudioImage]


class AiGenerationList(_t.TypedDict):
    generations: list[AiStudioImage]


class AiStudioVariationRequest(_t.TypedDict):
    prompt: _t.NotRequired[str]
    maturity: _t.NotRequired[AiMaturity]
    options: _t.NotRequired[AiStudioImageOptions]


class AiStudioPresets(_t.TypedDict):
    presets: dict[str, _t.Any]


class AiWorkflowList(_t.TypedDict):
    workflows: list[AiOpaqueObject]


class AiWorkflowDefinitionRequest(_t.TypedDict):
    definition: dict[str, _t.Any]


class AiWorkflowEnvelope(_t.TypedDict):
    workflow: AiOpaqueObject


class AiWorkflowRemixRequest(_t.TypedDict):
    runRef: str
    definition: _t.NotRequired[dict[str, _t.Any]]


class AiWorkflowRunList(_t.TypedDict):
    runs: list[AiOpaqueObject]


class AiWorkflowRunRequest(_t.TypedDict):
    templateRef: str
    revision: _t.NotRequired[int]
    bindings: _t.NotRequired[list[AiWorkflowRunRequestBindingsItem]]
    profile: _t.NotRequired[str]
    maturity: _t.NotRequired[AiMaturity]


class AiWorkflowRunRequestBindingsItem(_t.TypedDict):
    role: str
    kind: _t.Literal["ASSET", "IDENTITY", "VALUE"]
    assetRef: _t.NotRequired[str]
    identityRef: _t.NotRequired[str]
    value: _t.NotRequired[str]


class AiWorkflowRunEnvelope(_t.TypedDict):
    run: AiOpaqueObject


class ApprovalRequired(_t.TypedDict):
    """The `202` body your application receives when an operation needs a person's approval. Nothing was done.
    """

    code: _t.Literal["APPROVAL_REQUIRED"]
    error: str
    approvalId: str
    status: ActionRequestStatus
    reason: ActionRequestReason
    expiresAt: str
    requestId: _t.NotRequired[str | None]


ActionRequestStatus: _t.TypeAlias = _t.Literal[
    "PENDING",
    "APPROVED",
    "DECLINED",
    "EXPIRED",
    "CONSUMED",
    "REVOKED",
]
#: The status of an approval request. Reads show the effective status.


ActionRequestReason: _t.TypeAlias = _t.Literal["NO_POLICY", "POLICY_REQUIRES_APPROVAL", "LIMIT_EXCEEDED"]
#: Why the action was not automatic: no policy (the default), a policy that asks for approval, or over a
#: limit.


class RateLimitError(_t.TypedDict):
    code: _t.Literal["RATE_LIMIT_EXCEEDED", "TOO_MANY_MESSAGES"]
    error: str
    details: _t.NotRequired[RateLimitErrorDetails]
    requestId: str | None


class RateLimitErrorDetails(_t.TypedDict):
    retryAfterSec: int
    level: _t.NotRequired[RateLimitErrorDetailsLevel]


RateLimitErrorDetailsLevel: _t.TypeAlias = _t.Literal[
    "conversation",
    "sender",
    "creator",
    "application",
    "agency",
    "platform",
]
#: The DM send limit that refused the message, set only with `TOO_MANY_MESSAGES`. It is never a quota, a count
#: or a key.


class OAuthTokenError(_t.TypedDict):
    """The error body of the token endpoint (`client_credentials`) and of application token revocation (RFC
    7009), as defined by RFC 6749, section 5.2. It is not the `Error` envelope.
    """

    error: OAuthTokenErrorError
    error_description: _t.NotRequired[str]


OAuthTokenErrorError: _t.TypeAlias = _t.Literal[
    "invalid_request",
    "invalid_client",
    "unauthorized_client",
    "unsupported_grant_type",
    "invalid_scope",
    "temporarily_unavailable",
]


ProviderAssetImport = _t.TypedDict(
    "ProviderAssetImport",
    {
        "import": 'ProviderAssetImportImport',
    },
)


MassMessageInsightsWindow = _t.TypedDict(
    "MassMessageInsightsWindow",
    {
        "from": 'str',
        "to": 'str',
    },
)


__all__ = [
    "Account",
    "AcknowledgedResult",
    "ActionRequestReason",
    "ActionRequestStatus",
    "AiAutomation",
    "AiAutomationCapabilities",
    "AiAutomationCreateRequest",
    "AiAutomationRevisionRequest",
    "AiAutomationRunRequest",
    "AiAutomationStateRequest",
    "AiCopilotProposalApproveRequest",
    "AiCopilotProposalApproveRequestAuthorship",
    "AiCopilotProposalDecision",
    "AiCopilotProposalDecisionProposal",
    "AiCopilotTurnEnvelope",
    "AiCopilotTurnRequest",
    "AiFanReplySendRequest",
    "AiFanReplySendRequestAuthorship",
    "AiFanReplySent",
    "AiFanReplySentMessage",
    "AiFanReplySuggestion",
    "AiFanReplySuggestionAccepted",
    "AiFanReplySuggestionAcceptedSuggestion",
    "AiFanReplySuggestionRequest",
    "AiFanReplySuggestionSuggestion",
    "AiFanReplySuggestionSuggestionFailure",
    "AiGenerationEnvelope",
    "AiGenerationList",
    "AiIdentityMinimalEnvelope",
    "AiIdentityMinimalEnvelopeIdentity",
    "AiIdentityMinimalEnvelopeIdentityPermissions",
    "AiItems",
    "AiMaturity",
    "AiOpaqueObject",
    "AiStudioCancelResult",
    "AiStudioImage",
    "AiStudioImageOptions",
    "AiStudioImageOptionsLook",
    "AiStudioImageRequest",
    "AiStudioPresets",
    "AiStudioVariationRequest",
    "AiVoiceAccepted",
    "AiVoiceAcceptedVoice",
    "AiVoiceRequest",
    "AiWorkflowDefinitionRequest",
    "AiWorkflowEnvelope",
    "AiWorkflowList",
    "AiWorkflowRemixRequest",
    "AiWorkflowRunEnvelope",
    "AiWorkflowRunList",
    "AiWorkflowRunRequest",
    "AiWorkflowRunRequestBindingsItem",
    "ApplicationEnvironment",
    "ApplicationMe",
    "ApplicationMeAgency",
    "ApplicationMeApplication",
    "ApplicationRateLimits",
    "ApplicationScope",
    "ApplicationStatus",
    "ApplicationTokenResponse",
    "ApplicationTokenRevocationRequest",
    "ApprovalRequired",
    "AssetDeleted",
    "AssetLifecycleResult",
    "Authorship",
    "BlockChange",
    "BlockState",
    "BulkMessagesRequest",
    "BulkMessagesRequestItemsItem",
    "BulkMessagesResult",
    "BulkMessagesResultItemsItem",
    "BuyerContactRefusal",
    "BuyerContext",
    "BuyerConversationOpened",
    "BuyerInterestContact",
    "BuyerInterestDay",
    "BuyerInterestDetail",
    "BuyerInterestPage",
    "BuyerInterestSignal",
    "BuyerInterestSignalCount",
    "BuyerInterestSummary",
    "Capabilities",
    "CapabilitiesAuthentication",
    "CapabilitiesAuthenticationClientAuthMethodsItem",
    "CapabilitiesCreatorsItem",
    "CapabilitiesDeprecationsItem",
    "CapabilityOperation",
    "ChatConversationPage",
    "ChatConversationRow",
    "ChatConversationRowCounterpart",
    "ChatConversationRowLastMessage",
    "ClaimResponseRequest",
    "ClientCredentialsTokenRequest",
    "ContentAttachment",
    "ContentAttachmentEnvelope",
    "ContentComment",
    "ContentCommentAuthor",
    "ContentCommentWritten",
    "ContentCreated",
    "ContentItem",
    "ContentItemAudience",
    "ContentItemEnvelope",
    "ContentPage",
    "ContentPageItemsItem",
    "ContentPageItemsItemAudience",
    "ContentReview",
    "ContentReview2",
    "ContentReview2Rejection",
    "ContentStatus",
    "ConversationCoordination",
    "ConversationCoordinationAutomation",
    "ConversationCoordinationHandoff",
    "ConversationCoordinationLease",
    "ConversationFanFacets",
    "ConversationInboxPage",
    "ConversationInboxRow",
    "ConversationInboxRowCounterpart",
    "ConversationInboxRowLastMessage",
    "ConversationInboxRowLastMessageAttachments",
    "ConversationInboxRowLastMessageAttachmentsKind",
    "ConversationLease",
    "ConversationLeaseReleased",
    "ConversationLinksPage",
    "ConversationLinksPageItemsItem",
    "ConversationMediaPage",
    "ConversationMediaPageItemsItem",
    "CounterMarketplaceNegotiationRequest",
    "CreateContentRequest",
    "CreateContentRequestAudience",
    "CreateMarketingLinkRequest",
    "CreateMarketingLinkRequestDeclaredChannel",
    "CreateMarketingLinkRequestUtm",
    "CreateMarketplaceListingRequest",
    "CreateMassMessageRequest",
    "CreateMassMessageRequestAuthorship",
    "CreateMassMessageRequestUnlockPrice",
    "CreateMediaAlbumRequest",
    "CreateMediaFetchGrantRequest",
    "CreateSubscriptionPlanVersionRequest",
    "CreateUploadRequest",
    "Currency",
    "CustomFanList",
    "CustomFanListEnvelope",
    "DeleteContentResponse",
    "DeleteMessageAutomationResponse",
    "DeleteOwnContentCommentResponse",
    "DeliveryRequest",
    "DeliveryResult",
    "DirectMessage",
    "DirectMessageKind",
    "DirectMessageLifetime",
    "DirectMessageReactionsItem",
    "DirectMessageReplyTo",
    "DirectMessageTip",
    "EditMessageRequest",
    "EditMessageResponse",
    "Error",
    "EventCheckpointCommitRequest",
    "EventCheckpointCommitted",
    "EventCheckpointLease",
    "EventPage",
    "Fan",
    "FanCounts",
    "FanEnvelope",
    "FanLabel",
    "FanListDetail",
    "FanListDetailItemsItem",
    "FanListIndex",
    "FanListIndexListsItem",
    "FanListKey",
    "FanListMembersAdded",
    "FanListMembersRemoved",
    "FanListNameRequest",
    "FanNicknameRequest",
    "FanNote",
    "FanNoteEnvelope",
    "FanNoteList",
    "FanNoteRequest",
    "FanPage",
    "FanPresenceResult",
    "FanPresenceResultPresenceValue",
    "FanRefsRequest",
    "FencingToken",
    "FinalizeUploadRequest",
    "FinalizedUpload",
    "FinalizedUploadAsset",
    "GetConversationTriageResponse",
    "GetConversationTriageResponseItemsItem",
    "GetMessageAutomationResponse",
    "GetUnreadCountResponse",
    "HandoffRequest",
    "HandoffResult",
    "IceBreakerConfig",
    "IceBreakerConfigUnlockPrice",
    "IceBreakerEnvelope",
    "ImportProviderAssetRequest",
    "IntegrationEvent",
    "IntegrationEventType",
    "LeaseRequest",
    "ListAccountsResponse",
    "ListContentAttachmentsResponse",
    "ListContentCommentsResponse",
    "ListContentReview",
    "ListConversationPresenceResponse",
    "ListConversationPresenceResponsePresenceValue",
    "ListConversationSpendResponse",
    "ListConversationSpendResponseItemsItem",
    "ListConversationSpendResponseItemsItemLifetimeSpend",
    "ListMessageTemplatesResponse",
    "ListPinnedConversationsResponse",
    "MarkReadResult",
    "MarketingLink",
    "MarketingLinkDeclaredChannel",
    "MarketingLinkEnvelope",
    "MarketingLinkOutcomes",
    "MarketingLinkOutcomesRevenue",
    "MarketingLinkPage",
    "MarketingLinkTraffic",
    "MarketingLinkUtm",
    "MarketplaceCustomRequest",
    "MarketplaceCustomRequestAgreement",
    "MarketplaceCustomRequestPage",
    "MarketplaceCustomRequestPresentation",
    "MarketplaceCustomRequestRequirements",
    "MarketplaceCustomRequestRequirementsDeliverable",
    "MarketplaceCustomRequestRequirementsDeliverableKind",
    "MarketplaceCustomRequestRequirementsDelivery",
    "MarketplaceCustomRequestTarget",
    "MarketplaceDeal",
    "MarketplaceDealPage",
    "MarketplaceDocument",
    "MarketplaceEmptyRequest",
    "MarketplaceInboxRequest",
    "MarketplaceInboxRequestAgreement",
    "MarketplaceInboxRequestPresentation",
    "MarketplaceInboxRequestRequirements",
    "MarketplaceInboxRequestRequirementsDeliverable",
    "MarketplaceInboxRequestRequirementsDeliverableKind",
    "MarketplaceInboxRequestRequirementsDelivery",
    "MarketplaceInboxRequestTarget",
    "MarketplaceListing",
    "MarketplaceListingMediaReview",
    "MarketplaceListingPage",
    "MarketplaceListingPendingReview",
    "MarketplaceListingPresentation",
    "MarketplaceListingReviewedImage",
    "MarketplaceListingTerms",
    "MarketplaceListingTermsDeliverable",
    "MarketplaceListingTermsDeliverableKind",
    "MarketplaceListingTermsDelivery",
    "MarketplaceListingTermsRevisions",
    "MarketplaceMoney",
    "MarketplaceNegotiation",
    "MarketplaceNegotiationPage",
    "MarketplaceNegotiationSubject",
    "MarketplaceNegotiationTransitionRequest",
    "MarketplaceServiceKind",
    "MarketplaceVersionRequest",
    "MassMessage",
    "MassMessageEarnings",
    "MassMessageEnvelope",
    "MassMessageInsights",
    "MassMessageInsightsByCampaignItem",
    "MassMessageInsightsWindow",
    "MassMessageOpens",
    "MassMessagePage",
    "MassMessageStatus",
    "MassMessageUnlock",
    "MassMessageWriteEnvelope",
    "MediaAlbum",
    "MediaAlbumAssetPage",
    "MediaAlbumLifecycle",
    "MediaAlbumMembership",
    "MediaAlbumPage",
    "MediaAskingPriceValue",
    "MediaAskingPriceValueObject",
    "MediaAssetAskingPrice",
    "MediaAssetAskingPriceRequest",
    "MediaAssetDetail",
    "MediaAssetDetailRenditionsItem",
    "MediaAssetMaturity",
    "MediaAssetPage",
    "MediaAssetStatuses",
    "MediaAssetStatusesAssetsItem",
    "MediaAssetUsagePage",
    "MediaFetchGrant",
    "MediaKind",
    "MediaStatus",
    "MediaStorage",
    "MediaTag",
    "MediaTagAssignment",
    "MediaTagItems",
    "MediaTagNameRequest",
    "MediaTagPage",
    "MessageAutomationHistory",
    "MessageAutomationHistoryRule",
    "MessageAutomationHistorySendsItem",
    "MessageAutomationHistorySendsItemSuppressedReason",
    "MessageAutomationList",
    "MessageAutomationRule",
    "MessageAutomationRuleStats",
    "MessageAutomationRuleUnlockPrice",
    "MessageAutomationTrigger",
    "MessageEnvelope",
    "MessageForwardPage",
    "MessageMedia",
    "MessagePage",
    "MessagePageConversation",
    "MessagePageConversation2",
    "MessageQuote",
    "MessageSearchPage",
    "MessageSearchPageItemsItem",
    "MessageStatus",
    "MessageTemplate",
    "MessageTemplateEnvelope",
    "MessageTemplateOffer",
    "MessageTemplateWrite",
    "MessageTemplateWriteUnlockPrice",
    "MessageWindow",
    "MessageWindowAnchor",
    "ModerationState",
    "OAuthTokenError",
    "OAuthTokenErrorError",
    "OkResult",
    "OpenFanConversationResponse",
    "OpenMarketplaceNegotiationRequest",
    "OpenMarketplaceNegotiationRequestSubject",
    "OrderClaimsView",
    "OrderConversationPage",
    "OrderConversationRow",
    "OrderCounterparts",
    "OrderCounterpartsItemsItem",
    "OrderCounterpartsItemsItemAvatar",
    "PaidMessageQuote",
    "PaidMessageQuoteEnvelope",
    "PaidMessageQuotePrice",
    "PaidMessageQuoteRequest",
    "PaidMessageQuoteRequestAttachmentsItem",
    "PaidMessageQuoteRequestAuthorship",
    "PaidMessageQuoteRequestPrice",
    "PaidMessageSendResult",
    "PaidMessageTerms",
    "PaidMessageTermsSent",
    "PartnerOrderMessage",
    "PartnerOrderMessageAuthorship",
    "PartnerOrderMessageEnvelope",
    "PartnerOrderMessageRequest",
    "PartnerOrderMessageRequestAuthorship",
    "PartnerOrderMessageSource",
    "PartnerOrderThread",
    "PartnerOrderThreadConversation",
    "PartnerOrderThreadOrder",
    "PinMessageRequest",
    "PpvAttributionOutcome",
    "PpvAttributionOutcomeAllocationsItem",
    "PpvEconomics",
    "PresenceResult",
    "PresenceResultPresence",
    "ProfileEnvelope",
    "ProfileEnvelopeProfile",
    "ProfilePresentation",
    "ProviderAssetImport",
    "ProviderAssetImportImport",
    "ProviderAssetSearchPage",
    "ProviderAssetSearchPageResultsItem",
    "PublicKeyAlgorithm",
    "QueueMassMessageRequest",
    "QueueMassMessageRequestAuthorship",
    "RateLimitError",
    "RateLimitErrorDetails",
    "RateLimitErrorDetailsLevel",
    "RecordMarketplaceDealRequest",
    "RecordedResult",
    "RefundRequest",
    "RefundRequestQueue",
    "RefundRequestStatus",
    "RemoveContentCommentResponse",
    "ReorderContentAttachmentsRequest",
    "ReorderContentAttachmentsResponse",
    "ReplaceMarketplaceListingOfferRequest",
    "ReplaceMarketplaceListingOfferRequestAddonsItem",
    "ReplaceMarketplaceListingOfferRequestPackagesItem",
    "ReplaceMarketplaceListingOfferRequestPackagesItemDelivery",
    "ReplaceMarketplaceListingOfferRequestPackagesItemRevisions",
    "ReplaceMarketplaceListingSamplesRequest",
    "ReplyToContentCommentRequest",
    "ReportMessageRequest",
    "ReportMessageResponse",
    "ReportMessageResponseReport",
    "SandboxSimulateRequest",
    "SandboxSimulation",
    "SandboxSimulationEventsItem",
    "SandboxSimulationKind",
    "ScheduleContentRequest",
    "ScheduleContentResponse",
    "SegmentCriteria",
    "SegmentCriteriaFanList",
    "SegmentCriteriaOption1",
    "SegmentCriteriaOption1Type",
    "SegmentCriteriaRecentConversations",
    "SegmentCriteriaSpenders",
    "SellerOrder",
    "SellerOrderCreator",
    "SellerOrderFulfilment",
    "SellerOrderPage",
    "SellerOrderRow",
    "SellerOrderRowFulfilment",
    "SendMessageRequest",
    "SendMessageRequestAuthorship",
    "SendPaidMessageRequest",
    "SendPaidMessageRequestAttachmentsItem",
    "SendPaidMessageRequestAuthorship",
    "SendPaidMessageRequestPrice",
    "SenderRole",
    "SetConversationNicknameRequest",
    "SetEarningsGoalRequest",
    "SetMarketplaceListingCoverRequest",
    "SignUploadPartsRequest",
    "SignedUploadParts",
    "SignedUploadPartsPartsItem",
    "SnoozeConversationRequest",
    "SpendTier",
    "Subscriber",
    "SubscriberPage",
    "ToggleMessageReactionRequest",
    "ToggleMessageReactionResponse",
    "ToggleMessageReactionResponseReaction",
    "TopFan",
    "TopFanList",
    "UpdateContentRequest",
    "UpdateContentRequestAudience",
    "UpdateMarketingLinkRequest",
    "UpdateMarketingLinkRequestDeclaredChannel",
    "UpdateMarketplaceListingPresentationRequest",
    "UpdateMarketplaceListingTermsRequest",
    "UpdateMassMessageRequest",
    "UpdateMassMessageRequestAuthorship",
    "UpdateMassMessageRequestPrice",
    "UpdateMassMessageRequestUnlockPrice",
    "UpdateMediaAlbumRequest",
    "UpdateProfileRequest",
    "UploadKind",
    "UploadSessionCreated",
    "UploadSessionCreatedUploadMultipart",
    "UploadSessionCreatedUploadPut",
    "UploadSessionCreatedUploadSession",
    "UpsertIceBreakerRequest",
    "UpsertIceBreakerRequestAuthorship",
    "UpsertIceBreakerRequestUnlockPrice",
    "UpsertMessageAutomationRequest",
    "UpsertMessageAutomationRequestAuthorship",
    "UpsertMessageAutomationRequestUnlockPrice",
    "UpsertMessageAutomationResponse",
    "VaultAsset",
    "VaultPage",
]
