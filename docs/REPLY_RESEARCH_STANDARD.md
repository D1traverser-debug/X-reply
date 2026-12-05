# Reply Research and Writing Standard

Status: candidate project standard. It is not yet wired to a model provider or approved as a shared SMS method.

## Purpose

Select posts that deserve a thoughtful contribution, not posts that merely contain keywords or have high engagement. Produce concise, natural English replies that add something specific to the conversation.

## Candidate eligibility

A candidate must pass all deterministic checks:
- standalone original post; no reply, quote, repost, or missing relationship evidence;
- English language;
- post age between 0 and 10 minutes at evaluation time;
- public and accessible; reject protected or unavailable source material;
- source text and metadata parse completely.

Deterministic eligibility is not a quality verdict.

## Research dimensions

Score each dimension 0–5 and cite the observed evidence:

1. **Substance** — a concrete idea, observation, claim, event, result, question or useful detail is present.
2. **Originality / information gain** — the post contributes more than a recycled headline, generic opinion, engagement bait or copied slogan.
3. **Conversation value** — a reply can add a useful distinction, implication, counterexample, context, question or concise joke without forcing relevance.
4. **Topical fit** — the post is relevant to the account's established interests and public voice; topical match alone is insufficient.
5. **Source reliability** — claims can be attributed to the author or checked against primary sources; separate verified facts from claims, speculation and satire.
6. **Reply opportunity** — there is a clear, non-intrusive reason for this account to participate, and a reply would be welcome rather than unsolicited noise.

The author’s follower count, verification badge and engagement are context signals, never substitutes for the six dimensions.

## Decision labels

- SKIP: weak substance, low information gain, unclear context, misinformation risk, sensitive target, no authentic contribution, or poor fit.
- RESEARCH_MORE: a material claim needs verification or context is missing.
- DRAFT_ONLY: content is worth discussing, but the interaction is not eligible for automated reply.
- OPTED_IN_REPLY_CANDIDATE: recipient intent is evidenced by an allowed interaction and opt-out state is clear. This label alone does not override any platform approval requirement.

## Reply construction

A reply should:
- respond to the actual point, not merely repeat the topic;
- add one clear increment of value: a distinction, implication, counterexample, useful context, precise question or genuinely fitting humor;
- use idiomatic, compact English and the account's restrained, conversational voice;
- avoid generic praise, empty agreement, fake certainty, fabricated personal experience, engagement bait and unnecessary hashtags;
- avoid paraphrasing the source as if it were new information;
- avoid copying a phrase from the source unless the phrase itself is the subject of the response;
- make no unsupported factual claim and preserve uncertainty.

Default length: one sentence, usually 8–24 words. Use a second sentence only when needed for accuracy or clarity.

## Dual-pass review

### Pass A — authoring
Read the original post, relevant linked/primary source when needed, author context and conversation context. Decide whether a reply adds value. Draft one reply and record the specific contribution.

### Pass B — adversarial review
Review the draft without relying on the author's rationale. Test:
- Is it actually responsive to the post?
- Does it add information or a distinct perspective?
- Is the English idiomatic and concise?
- Is any factual claim unsupported or overconfident?
- Does it misread irony, sarcasm, memes, cultural references or the author's intent?
- Does it sound templated, promotional, flattering or AI-generated?
- Could the recipient reasonably experience it as spam or an unwanted interruption?

Reject or revise when any critical question fails. A second pass by the same model is a second review pass, not an independent reviewer attestation.

## Hard rejection conditions

Never draft or publish when:
- the post is not provably an original standalone post;
- a material claim cannot be checked and the reply would amplify it;
- the context is ambiguous or the post is satire that the draft misreads;
- the reply is generic, repetitive, promotional, harassing, invasive or off-topic;
- the reply repeats a previously published reply or targets the same interaction twice;
- recipient opt-in, applicable platform approval or user-level automation consent is absent.

## Evidence and learning

For every evaluated candidate retain only the minimum public evidence needed for deduplication and quality measurement: post ID, timestamps, decision label, rubric scores, short rationale, reply ID if any, and sanitized error code. Do not store OAuth tokens, DMs, private account data or raw owner conversations.

Track false positives, false negatives, drafts rejected by review, factual corrections, recipient opt-outs and reply outcomes. Treat engagement as an outcome metric, not as proof of reply quality. Any shared-method promotion must follow the SMS self-learning evidence ladder: real case, two distinct replays, counterexample, transfer, regression, rollback, owner-burden comparison, independent readback, CAOS acceptance and versioned change.
