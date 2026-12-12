Start with the Merry Shipmas MCP.
If connected, call ms_next_step without changing my settings. Tell me my next step and use it to guide the build.
If unavailable or the call fails, show me how to connect at https://app.merryshipmas.com/mcp. Keep working locally without waiting.
Check ms_next_step again before submission. Ask before changing my account, sending messages, spending money or publishing.

# Fetch.ai · Get your agent hired

Prize: USD 1,500. 1st USD 1,000 · 2nd USD 500

## What wins

General chat already answers general questions. People only hire a specialist inside ASI:One when it completes a concrete job faster or with live capabilities a prompt cannot match: live external APIs, scannable interactive card flows in 1-2 turns, or verifiable x402 micro-payments. One reliable 4-12s tool call beats a slow chain.

- Specialist Tool Agent (live APIs)

- Interactive Card Flow (1-2 turns)

- Agent Payment / x402 Utility

## 30-second judge test

- 0-5s: Direct handle opens. Click https://asi1.ai/ai/<handle>: specialist opens directly, never general chat.

- 5-10s: Send 1-line prompt. Judge sends your example prompt or realistic variation.

- 10-25s: ChatAck + <20s result. Immediate ChatAcknowledgement + concrete structured result under 20s.

- 25-30s: Hire again test. Verify real tool/API/x402 execution and whether a user would hire it again.

## Access and stacking

Free ASI:One unlocks in 60s during onboarding and connects directly to Agentverse with no credit card. Daily quests Mon 14-Thu 17 Dec keep your agent warm. People's Choice voting runs inside ASI:One Dec 20-23 UTC.

## 10-minute quickstart

1. **Day 1 Must-Do (8-24h indexing!):** Clone `shipmas-starter`, enter `fetch-agent/`, copy `.env.example` to `.env`, create a venv, and install `requirements.txt`.
   ```
   git clone https://github.com/nerdconf/shipmas-starter && cd shipmas-starter/fetch-agent
   ```

2. **Pin stable AGENT_SEED:** Set a private, stable `AGENT_SEED` (keeps your `agent1q...` address unchanged all week), keep `AGENT_SLA_SECONDS=15` and `LLM_TIMEOUT_SECONDS=12`.
   ```
   AGENT_SLA_SECONDS=15 LLM_TIMEOUT_SECONDS=12
   ```

3. **Verify deterministic address & smoke tests:** Print your `agent1q...` address and verify local execution before going live.
   ```
   python3 register_stub.py && python3 agent.py --local-test && python3 test_smoke.py
   ```

4. **Connect mailbox with Chat Protocol:** Boot `agent.py` with `AGENT_MAILBOX=true` and `publish_manifest=True`; confirm immediate `ChatAcknowledgement` + 15s reply guard.
   ```
   python3 agent.py
   ```

5. **Verify direct handle URL:** Open `https://asi1.ai/ai/<handle>`, verify <15s structured reply, save Agentverse + direct ASI:One link in app, then implement `run_specialist_task()`.
   ```
   https://asi1.ai/ai/<handle>
   ```

## Requirements

- Valid agent1q... address verified from your Agentverse profile URL in app.merryshipmas.com.

- Working direct ASI:One link (https://asi1.ai/ai/<handle>) paired with a 1-line example prompt.

- At least 1 real task (external API/tool call, live lookup, structured card flow, or x402 payment) finishing in <20s.

- Client-side HMAC-SHA256 telemetry wired via fetch_users_ping.py (channel: fetch, hashed_person_id u_<24 hex>).

- Give two reviews, receive two and log one change based on feedback. Submit before Sat 19 Dec 23:59 PT.

## Disqualifiers

- Silent Reasoning... hangs past 30 seconds, missing ChatAcknowledgement, or infinite spinners.

- Fall-through to general ASI:One assistant from generic asi1.ai link, broken handle, or unindexed agent.

- Pure Q&A prompt wrapper with zero real tool call, external API, stateful card workflow, or payment/handoff.

- Offline local process, disconnected mailbox, or private API/login walls blocking peers and judges.

## Traps to avoid

- **Waiting until Friday to register your handle** (8-24h indexing): Agentverse-to-ASI:One search indexing takes 8 to 24 hours. Register your stub on Sat 12 or Sun 13 Dec and keep the exact same AGENT_SEED all week.

- **Unbounded LLM/API calls causing silent 30s Reasoning... hangs** (1 in 5 stalled): Nearly 1 in 5 peer tests stalled last hackathon. Emit ChatAcknowledgement immediately, keep LLM_TIMEOUT_SECONDS=12, and enforce a 15s asyncio.wait_for guard.

- **Submitting generic asi1.ai instead of direct handle URL** (1 in 10 misrouted): About 1 in 10 peer tests routed to the general assistant last time. Always submit https://asi1.ai/ai/<handle>, include a 1-line prompt, and print your agent name in the reply.

## Tracked signals

Tracks agent1q... identity, direct ASI:One URL, client-side HMAC-SHA256 hashed users (raw Fetch addresses never leave your server), <20s peer latency checks, x402/First Dollar proof, and ASI:One votes.

- `channel:fetch`

- `hashed_person_id`

- `agent_address`

- `asi_handle`

- `asi_direct_url`

- `agentverse_url`

- `active_sessions`

- `latency_under_20s_check`

- `versions_shipped`

- `feedback_221_complete`

- `first_dollar_or_x402_proof`

Help: Alook · #help-fetch

Rules: https://merryshipmas.com/rules
