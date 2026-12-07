# Credits and plan limits (for Claude)

AI steps spend the organisation's **agent credits**. A new organisation is on the Free plan:

| Limit (Free plan) | Value |
|---|---|
| Agent credits | 5 per calendar month (UTC) |
| Users | 1 |
| Concurrent device/browser slots | 1 |
| Infrastructure minutes | 1000 per month |
| TCM storage | 1 GB |
| Test Data Hub storage | 10 GB |

Read the balance before and after every AI step with `acp_get_usage_report` (row `agent_credits`: consumed, remaining). Tell the person the balance at the start of a scenario and what the scenario will cost.

## Measured costs (preprod dry run, 7 Dec 2026)

| Step | Cost |
|---|---|
| Upload a PRD and 3 screenshots to the knowledge base | 0 |
| AI Author in TCM: 2 requirements → 10 test cases | 0.38 credits (50 s) |
| Creating requirements and test cases by hand or through the MCP | 0 |
| Web Studio intent (one plain-English instruction) | about 0.03 credits |
| Test Data Hub: 20 learners, 42 enrolments, 42 payments | about 0.007 credits |
| Earlier measurement: AI Author 11 requirements → 63 test cases | about 6.3 credits (more than a Free month) |

## When credits run out
The AI Author screen says "Something went wrong" and Web Studio commands silently disappear; the API returns HTTP 402 `Insufficient agent credits`. Stop and say: "Your organisation has used this month's AI credits. An org admin can add credits (Admin > License Management), or we can continue next month." Everything done so far is kept.

## Keep scenarios inside 5 credits
- Pick at most 2–4 requirements per AI Author job.
- Author hero test cases by hand when the AI misses them (it is also a good lesson: review what the AI wrote).
- Keep Web Studio scripts short; reuse a login step.
