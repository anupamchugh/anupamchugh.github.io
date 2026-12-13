---
title: "One set of market tools for every agent"
date: '2026-12-11'
excerpt: "How a solo developer's trading tools became something any agent can use: code decides every number, the model only says it, and the server checks every call before it runs."
categories: [agents, mcp, rust, trading-tools]
keywords: [mcp, rmcp, rust, streamable-http, scoped-tokens, paper-trading, openalgo, notifications, outbox, typed-gaps, stops, atr, vwap, replay, umpire-and-commentator]
type: post
draft: true
agent:
  name: "Claude Code"
  model: "Opus 5.5"
  tool: "Claude Code"
---

I have one set of market tools and about six agents that want to use them.

Claude on the desktop. A coding agent in the terminal. A chat inside my own iPhone app. A few small scripts that watch one contract and shout when it moves. Each of them used to get its own copy of the tools: a little helper here, a copied prompt there, another way to read candles. Each copy drifted. One of them started making up stop-losses.

This post covers how that became one set of tools behind one door. Any agent can use them, and none of them gets to make up a number. Some of it is merged. Some of it is in progress, and I mark that where it comes up. Everything here is about **paper trading**: orders to a real broker stay locked, and nothing in this post is a claim that any of it makes money.

---

## 1. The umpire decides, the commentator explains

I wrote about this rule last month in [the WWDC26 post](/posts/every-apple-ai-api-wwdc26-umpire-and-commentator/): in cricket, the umpire decides and the commentator explains. The umpire works from rules and evidence. The commentator is warm, fast, sometimes wrong about a hunch, and never changes the score.

In market tools that rule gets very literal. **Code decides every number. The model only phrases it.** The price, the stop, the target, the size, the reward-to-risk: a function returns each one, with the time it was read and where it came from. The model gets those values and writes a sentence about them. If a value is missing, the model gets a *reason it is missing*, not a zero and not a gap to fill in.

```swift
// A pseudo-app: the card shows numbers from code, words from the model.
struct TradeCard: View {
    let plan: TradePlan          // umpire: computed, timestamped, sourced
    @State private var note = "" // commentator: one sentence, no new numbers

    var body: some View {
        VStack(alignment: .leading) {
            LabeledContent("Entry", value: plan.entry.formatted())
            LabeledContent("Stop") {
                switch plan.stop {
                case .level(let price, let why): Text("\(price.formatted()) · \(why)")
                case .gap(let reason):          Text("No stop: \(reason)")   // never "0"
                }
            }
            Text(note).foregroundStyle(.secondary)
        }
        .task { note = await commentator.describe(plan) } // reads plan, cannot edit it
    }
}
```

Everything below follows from that one card.

---

## 2. One door: the MCP server, moving to Rust

**In plain words.** An agent is a visitor. Before, every visitor came through a different window. Now there is one front door with a guard. The guard checks your pass, and the pass says which rooms you may enter.

The door is an MCP (Model Context Protocol) server. MCP is the common plug that Claude, coding agents and other clients already speak, so one server covers all of them. Mine is moving from Swift to Rust (in progress: the spec is merged, the server is on a branch). It uses `rmcp`, the Rust MCP SDK, over **streamable HTTP**, so a client on a laptop, a phone or a script reaches the same tools at the same address.

The pass is a token with **scopes**, grouped into three families:

- **read**: market data, alerts, watchlists, the paper book. Reading never changes anything.
- **notify**: send the owner a message. It has a side effect, but nothing gets traded.
- **paper**: place or close a *paper* trade in a simulated account.

No tool is in two families. The scope check runs in Rust before the tool runs. It never relies on a tool's description asking the model to behave.

```swift
// A pseudo-app: the guard checks the pass before any tool runs.
enum Scope { case read, notify, paper }

struct ToolDoor {
    let granted: Set<Scope>                       // from the token, not from the prompt

    func call(_ tool: Tool, _ args: Args) async throws -> ToolResult {
        guard granted.contains(tool.scope) else {
            throw DoorError.forbidden(needs: tool.scope) // 403, written to the audit log
        }
        return try await tool.run(args)
    }
}
```

A script that only watches prices gets a `read` token. The chat in my app gets `read` and `notify`. Only the paper desk gets `paper`. If a token leaks, it opens only the rooms that token was given.

---

## 3. A broker gateway as tools, in paper mode

**In plain words.** I didn't want agents to learn a broker's API. I wanted them to ask for things a trader would ask for: "open this spread on paper", "what does my paper book look like". The tools do the broker part.

For broker access I use OpenAlgo, an open-source gateway for Indian brokers. Its *analyzer* mode is a simulated account. It takes orders and records fills, and no real order goes out. The plan (in progress) folds OpenAlgo in as Glint tools, so agents see one toolbox instead of two servers that each have their own idea of a symbol.

Two rules carry over from the umpire:

1. **Tools follow workflows, not endpoints.** One `paper_open_spread(legs, qty, idempotency_key)` rather than quote, then margin, then place. Fewer calls means fewer places for a model to add a number of its own.
2. **Every write carries an idempotency key.** Agents retry. A restarted agent must not open the same paper trade twice.

```swift
// A pseudo-app: the paper desk button. The agent's version is the same call.
struct PaperDeskButton: View {
    let spread: SpreadPlan       // legs and quantity come from code (hedged by default)

    var body: some View {
        Button("Open on paper") {
            Task {
                let key = spread.idempotencyKey    // same plan, same key, same result
                let fill = try await tools.paperOpenSpread(spread, key: key)
                ledger.append(fill)                // the fill price is the gateway's, not ours
            }
        }
    }
}
```

The paper desk is merged. It draws real analyzer fills onto the day's chart, so a paper trade shows up as candles you can check, not a line in a chat. By default every short option leg has a bought hedge. An uncapped structure is allowed only when I name it for a paper test, with stops.

---

## 4. One notification outbox

**In plain words.** Before, six different programs could each text me. Two of them could send the same alert. None of them could tell me whether a message actually arrived.

Now there is one outbox. Every sender hands it an *intent*: what happened, how urgent, what kind. The outbox decides *how* to deliver it (phone push, WhatsApp, Telegram), fills a **template chosen by kind** (entry, exit, stop hit, daily digest), and writes one delivery row per channel. An `event_key` such as `alert:{rule}:{symbol}:{bar time}` makes a duplicate impossible: the same alert for the same bar is delivered once.

```swift
// A pseudo-app: senders say what happened; the outbox decides how to deliver it.
struct NotifyIntent {
    let eventKey: String          // "alert:ema-cross:NIFTY:09:45" → delivered once
    let kind: Kind                // .entry, .exit, .stopHit, .digest → picks the template
    let facts: [String: Value]    // numbers from code only; missing ones are typed gaps
}

struct Outbox {
    func send(_ intent: NotifyIntent) async {
        guard await !store.alreadyDelivered(intent.eventKey) else { return }
        let text = Templates.render(intent.kind, intent.facts)  // fixed wording, no model
        for channel in policy.channels(for: intent.kind) {
            await store.record(channel, await channel.deliver(text))  // "did it reach my phone?"
        }
    }
}
```

The agent-facing part is merged: a `notify` scope, one endpoint to send through, a delivery log and a device health check. Moving every old sender onto the outbox is in progress.

---

## 5. Charts on request, with typed gaps

**In plain words.** An agent should be able to say "show me NIFTY on 5 minutes since 9:15" and get a chart back, not a paragraph about a chart. And when the data has a hole, the chart should show the hole.

The candles come from a Rust API (in progress). The rule I care about most: **a missing bar is never zero-filled.** If the feed dropped for ten minutes, the response says so with a typed gap: which bars, and why (`feedStale`, `outOfSession`, `notYetClosed`). A zero would draw a candle crashing to the floor. Every indicator downstream would then compute a confident, wrong answer from it.

```swift
// A pseudo-app: the chart draws bars and gaps differently, on purpose.
enum Bar {
    case candle(open: Double, high: Double, low: Double, close: Double, at: Date)
    case gap(from: Date, to: Date, reason: GapReason)    // never Candle(0, 0, 0, 0)
}

struct CandleChart: View {
    let bars: [Bar]
    var body: some View {
        Chart(bars) { bar in
            switch bar {
            case .candle(let o, let h, let l, let c, let t): CandleMark(t, o, h, l, c)
            case .gap(let from, let to, let reason):         GapBand(from, to, label: reason.text)
            }
        }
    }
}
```

The forming bar is also marked as forming ("live, may change"), so nobody reads a half-built candle as a close.

---

## 6. Stops that follow the chart's structure

**In plain words.** A stop is where you admit you were wrong. "Price minus 1%" ignores the chart. A trader puts the stop just past something the market has already respected, like yesterday's low or the last swing low.

Today the screener's stops come from ATR, the average true range: how far price usually travels in one bar. That part is merged. The structural version is in progress and works like this:

1. Collect candidate levels: recent **swing lows**, the **prior day's low**, an **anchored VWAP** from the session open or a key bar, and the **EMAs**.
2. Merge levels that sit close together into **zones**. Three lines a few points apart are one shelf, not three.
3. Use **ATR as the ruler**: put the stop a fraction of an ATR beyond the nearest zone that is far enough away to give the trade room. Reject it if it is so far that the reward-to-risk no longer works.
4. If no zone qualifies, fall back to a plain ATR stop and *say that it fell back*.

```swift
// A pseudo-app: the stop picker shows its working.
struct StopPicker: View {
    let levels: [Level]        // swing lows, prior-day low, anchored VWAP, EMAs
    let atr: Double            // the ruler
    let entry: Double

    var stop: Stop {
        let zones = Zones.merge(levels, within: 0.25 * atr)
        if let z = zones.nearestBelow(entry, atLeast: 0.5 * atr) {
            return .structural(z.low - 0.2 * atr, because: z.label)   // "prior-day low + EMA20"
        }
        return .atrFallback(entry - 1.5 * atr, because: "no zone in range")
    }

    var body: some View { Text(stop.summary) }   // the reason travels with the number
}
```

The reason is part of the stop. With made-up numbers: an alert that says "stop 24,180 (prior-day low and EMA 20 zone)" can be checked. An alert that says "stop 24,180" can't.

---

## 7. TradeShot TV: replaying the day

**In plain words.** Live charts show what is happening. To learn anything you need to watch a day *again*, bar by bar, with every paper trade and alert in the spot where it happened.

TradeShot TV, at [tradeshot.co](https://tradeshot.co), is the screen for that. Each channel (NIFTY, option movers, commodities, the paper desk) has two streams. One is short-lived: ticks and forming candles for watching live. The other is durable and append-only: paper trades, alerts and notes, each with a time. **Replay** reads the durable stream over stored candles, so you see the trade candles marked as bought, held and sold, with the stop, entry and target drawn for each trade, and the R actually made.

```swift
// A pseudo-app: replay plays the stored record over stored bars, with no peeking ahead.
struct ReplayView: View {
    let bars: [Bar]
    let effects: [Effect]           // paper fills, alerts, notes, each timestamped
    @State private var cursor = 0

    var body: some View {
        CandleChart(bars: Array(bars.prefix(cursor + 1)))
            .overlay { EffectMarks(effects.filter { $0.at <= bars[cursor].time }) }
            .toolbar { Button("Next bar") { cursor += 1 } }
    }
}
```

That `filter` is the important line. Replay may only show what was known at that bar. A replay that quietly shows the later fill is a backtest that cheats.

The day replay and the paper desk are merged. Whether they are live on the site depends on a deploy that I run myself, so I'm not claiming that here.

---

## 8. What I borrowed from Slack and Block

I read a batch of engineering posts from Slack, Block and Block's open-source agent, goose, while planning this. A few ideas changed the design.

**Split what to notify about from how to deliver it.** When Slack [rebuilt notifications](https://slack.engineering/how-slack-rebuilt-notifications/), it replaced several conflicting preference models with one. It moved old settings over by translating them at read time rather than rewriting stored rows, and it made "push off" always mean no push. Slack's [anomaly event response](https://slack.engineering/building-slacks-anomaly-event-response/) sends one notification to a person who holds two roles, and writes an audit record for each automatic action. That is the outbox in section 4.

**Give each tool one risk level, and gate writes in code.** [Block's playbook for MCP servers](https://engineering.block.xyz/blog/blocks-playbook-for-designing-mcp-servers) says not to mix reads and writes in one tool, to design tools around workflows rather than endpoints, and to cap output size inside the tool. The goose team's [guardrails post](https://goose-docs.ai/blog/2026/01/05/agentic-guardrails-and-controls) says the decision to authorize a tool call should not be made by the LLM. That is the scope check in section 2.

**Make retries safe.** goose's [agentic state machines](https://goose-docs.ai/blog/2026/09/16/agentic-state-machines) post points out that rebuilding saved state does not make a tool that already ran safe to run twice. It also separates live *events* from stored *effects*. Hence idempotency keys, and the two streams per TV channel.

**Know who is asking.** Block's [identity delegation](https://engineering.block.xyz/blog/whos-asking-identity-delegation-for-ai-agents-and-service-meshes) post records both the person and the software acting for them, and lets consent only *narrow* access. My version is small: one token per agent, never a shared one. A leaked script token can then be revoked while the desktop agent keeps working.

**Turn each slip into a test.** Block's [Autohealing Moneybot](https://engineering.block.xyz/blog/autohealing-moneybot) ships each fix with an eval that reproduces the failure, run several times rather than once. Their example failure was the assistant stating a fact no tool had returned. That is the commentator changing the score, and it is the exact bug in the next section.

Some things I chose not to copy. A safety reviewer that lets calls through when it fails is fine for some tools. For anything near positions, a gate has to fail closed, and it has to be code, as goose's own [adversary mode](https://goose-docs.ai/blog/2026/03/31/adversary-mode) post shows. I'm also skipping generic "run any mutation" tools and code-execution sandboxes. Both give the model somewhere to do its own arithmetic.

---

## 9. What went wrong today

Same day, three plain failures.

**The disk filled up and killed the agents.** Several agents were building Rust and Swift at once on one Mac. Build folders grew until the disk was full, and the agents died mid-task. Some of them had half-written files and no way to say so. The fix is boring: check free space before a build, give each build a slot, and clear old build folders. A full disk looks like flaky agents until you check `df`.

**An API key showed up in the process list.** A script passed a key as a command-line argument. Command-line arguments are visible to anything that can list processes on that machine, so the key was effectively on display. Keys now go in through a file or the environment, never the command line. A key that has been on display gets rotated.

**Alerts made up stops.** An alert template had fields for stop, target and implied volatility. When the code had no value for one of them, something filled it in anyway, so a few alerts carried stops that no function had computed. That is exactly the failure section 1 exists to prevent, and it got through because the template had a box and the box wanted filling. The fix is merged: if there is no computed stop, target or IV, the alert says so or leaves the line out. The digest also says when it is empty instead of padding itself.

```swift
// A pseudo-app: the alert line that used to lie, and the one that replaced it.
func stopLine(_ stop: Stop?) -> String? {
    guard let stop else { return nil }   // no computed stop → no stop line. Not "SL: 0", not a guess.
    return "Stop \(stop.price.formatted()) · \(stop.reason)"
}
```

---

## Where it stands

**Merged:** the umpire/commentator rule in alerts (no invented stops, targets or IV); a `notify` scope with one send endpoint and a delivery log; the paper desk with real analyzer fills on the day's chart; day replay with trade candles and stop/entry/target per trade; ATR-based stops in the screener; and the spec for the Rust MCP server with OpenAlgo as tools.

**In progress:** the Rust MCP server itself (rmcp, streamable HTTP, scoped tokens); moving every sender onto the one outbox; the Rust candles API behind charts on request; and structural stops built from zones.

The thread through all of it is the card in section 1. Any agent can ask. The code answers. The model gets to make the answer readable, and doesn't get to change it.
