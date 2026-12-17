"""Settings for the help-center chatbot: AWS region + model ids."""

REGION = "us-east-1"
CHAT_MODEL_ID = "amazon.nova-lite-v1:0"

EMBED_MODEL_ID = "amazon.titan-embed-text-v2:0"
CHROMA_DIR = "chroma"
HELP_COLLECTION = "help_centre"
FORUM_COLLECTION = "forum"

AUDIT_LOG = "logs/audit.jsonl"

MEMORY_MODE = "window"

# ---------------------------------------------------------------------------------------------
# Trainer note: limits, options and fallbacks for the profile `rag-course` (read 2026-12-14).
# Not part of the walkthrough; delete before a commit if it should not reach the public repo.
#
# WHAT THE PROFILE MAY CALL (IAM policy `bedrock-two-models`, as the week-9 plan records it;
# the profile cannot read its own policy):
#   us-east-1 only, two models only:
#     amazon.nova-lite-v1:0          chat, Converse and ConverseStream
#     amazon.titan-embed-text-v2:0   embeddings, InvokeModel
#   Anything else is refused with AccessDeniedException, e.g. "us.amazon.nova-lite-v1:0"
#   (seen 2026-12-14) and every other Region.
#
# QUOTAS
#   Applied values: NOT readable with this profile (no servicequotas:ListServiceQuotas).
#   Read them in the console of the course account: Service Quotas > Amazon Bedrock.
#   Published us-east-1 defaults (AWS General Reference, read 2026-12-03, none adjustable):
#     Nova Lite   2,000 requests/min   4,000,000 tokens/min
#     Titan V2    6,000 requests/min     300,000 tokens/min
#   A new account can be given less, down to 0.
#   Seen working 2026-12-14: one Nova Lite call and one Titan V2 call. Volume not tested.
#
# WHAT THE DEMOS NEED
#   W9D5  01 + 02           about 60 Nova Lite calls over the day
#   W10D1 01 ingest.py      419 Titan V2 calls, about 33,000 tokens, in about a minute
#
# FALLBACKS, in order
#   1. "ThrottlingException: Too many tokens per day" on the first call = wrong profile.
#      The laptop's `default` profile is another account with 0 quota in the US Regions.
#      Fix: export AWS_PROFILE=rag-course   (check: echo $AWS_PROFILE)
#   2. Throttled on `rag-course` itself: no code change, let botocore slow down and retry:
#        export AWS_RETRY_MODE=adaptive
#        export AWS_MAX_ATTEMPTS=10
#   3. Chat model swap (each needs its ARN added to the IAM policy first):
#        "amazon.nova-micro-v1:0"      on-demand in us-east-1, cheaper, own quota
#        "us.amazon.nova-lite-v1:0"    cross-Region profile, own quota; the policy needs the
#                                      inference-profile ARN and the model ARN in us-east-1,
#                                      us-east-2 and us-west-2
#   4. Embeddings: Titan V2 is on-demand only (no cross-Region profile), so the only swap is
#      another Region, e.g. ca-central-1. That needs the policy ARN for that Region and a
#      separate Region constant, because REGION is shared with the chat model. Vectors from
#      one model stay compatible across Regions.
#   5. Quota really 0 or too low: AWS Support case, "Service limit increase", Bedrock, asking
#      for the published defaults above. Takes days, not a same-day fix.
# ---------------------------------------------------------------------------------------------