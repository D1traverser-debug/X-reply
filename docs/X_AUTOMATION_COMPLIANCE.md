# X Automation Compliance Gate

Status: mandatory release constraint, checked against X Help Center Automation Rules (updated April 2026).

## Permitted initial release

The initial production release is limited to read-only discovery and candidate research. It may search public posts through the official X API, filter and rank candidate posts, and prepare private drafts for human review. It must not send replies or mentions.

## Automated reply restrictions

The system must not automatically reply to arbitrary posts discovered through keyword search. X's Automation Rules prohibit unsolicited automated replies and specifically identify keyword-search-based automated replies as disallowed.

An automated reply is only eligible when:
1. the recipient has requested or clearly indicated in advance that they want to be contacted by this account;
2. the app has a clear, easy opt-out path and honors it immediately;
3. no more than one automated reply is sent per user interaction;
4. the reply targets the original post where the opt-in interaction occurred; and
5. any additional X approval required for the deployment is obtained.

X's current Automation Rules also state that deployment or operation of an AI-powered automated reply bot requires prior written and explicit approval from X. Treat that as a hard release gate. Do not infer approval from API access, OAuth scopes, paid API tier, or the account owner's consent.

## Engineering enforcement

- Publishing remains disabled by default.
- No discovery workflow may call the X post-creation endpoint.
- Do not interpret a public post, a follow, a like, a high engagement count or keyword match as recipient opt-in.
- Until the approval and opt-in requirements are implemented and evidenced, the only permitted output is a candidate report or a human-reviewed draft.
- Any change from read-only discovery to automated replies requires a separate policy review and acceptance test.

## Primary source

X Help Center, Automation Rules:
https://help.x.com/en/rules-and-policies/x-automation
