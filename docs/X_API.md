# X API integration notes

The implementation uses X API v2:
- Recent search: GET https://api.x.com/2/tweets/search/recent
- Create reply: POST https://api.x.com/2/tweets with a reply.in_reply_to_tweet_id field.

The current implementation requests author_id, created_at, conversation_id, referenced_tweets and lang so the filtering layer can classify source posts from structured fields.

Recent search access, rate limits, pricing and authentication scopes depend on the developer account and current X product tier. A successful code path does not prove the user's project has API entitlement.

The bearer token is used for read-only search. Reply creation requires a user-context access token with the required write permission. Do not assume an app-only bearer token can publish.

References:
- X Developer documentation: Search Posts — https://docs.x.com/x-api/posts/search/introduction
- X Developer documentation: Manage Posts — https://docs.x.com/x-api/posts/manage-tweets/introduction

Publishing remains disabled by default until credentials, scopes, billing/access tier and an authorized end-to-end test are verified.
