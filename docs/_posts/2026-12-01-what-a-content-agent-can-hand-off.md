---
title: "What a content agent can hand off"
date: '2026-12-01'
excerpt: "A Swift-shaped sketch for moving a screenshot into a draft, a meal request into Swiggy, and a gesture into a game."
categories: [Engineering, Apple Intelligence]
keywords: [swift, foundation models, agent tools, content builder, swiggy]
---

A model can describe a screenshot. Someone still has to decide where that description goes.

I tried this in a SwiftUI preview studio for ChughGPT. I selected a Housie mockup, asked Apple Intelligence for a caption, then saved it as a Markdown draft. That worked in the iPhone simulator. The screenshot and draft had different jobs. One was the record. The other was something I could edit.

The next part is a sketch for using that same shape across apps. A turn starts when someone asks for something. Each step leaves enough information for the next one to pick up.

```swift
// Pseudocode
let run = beginTurn(input: selectedPreview, prompt: "showcase.caption.v1")
let evidence = inspectScreenshot(run.input)
let proposal = generate(CaptionDraft.self, from: evidence)
let draft = review(proposal, alongside: evidence)

if userTapsSave {
    saveMarkdown(draft)
    recordStep(.savedDraft, evidenceID: evidence.id)
}
```

I want the run to say **Reading screenshot**, **Caption ready**, then **Saved draft** when those things happen. A model can stream a sentence before the draft is ready. Saving is the application's event.

### Dinner is a handoff

In Breakline 1.9, ask for a prepared meal and you get an **Open Swiggy** action. Browse and finish the order in Swiggy. The release ships that handoff.

```swift
// Pseudocode for the shipped boundary
if request.isForPreparedFood {
    showAction(.openSwiggy)
}
```

A cart builder would add several steps with different owners. Search returns the current products. The app can propose a basket for the chosen address. The first thing I'd want to see is the exact basket and which result it came from. That is a design for a future integration. The public release opens Swiggy. [Breakline handoff release notes](https://anupamchugh.github.io/posts/breakline-meets-swiggy/) · [Swiggy’s Instamart tool reference](https://mcp.swiggy.com/builders/docs/reference/instamart/)

### One hand can teach two different lessons

In a palm prototype, I can crop an image to the region I want to inspect, try a few contrast and edge filters, and draw candidate lines. Shadows show up as edges too. I want to move the proposed lines before asking an agent to describe them.

```swift
// Pseudocode for two separate inputs
let confirmedTrace = review(proposeCreases(in: alignedPalmImage))
let reflection = describe(geometry(of: confirmedTrace))

if armedAction == .repeatLastCall, gesture == .heldPinch {
    game.perform(.repeatLastCall)
}
```

The trace goes to the reading. The deliberate gesture goes to the game. A pinch can ask for the last Housie number. The room still owns that number. [Core Image](https://developer.apple.com/documentation/coreimage) · [Vision hand pose](https://developer.apple.com/documentation/vision/detecthumanhandposerequest)

### Keep a small record

I'd version the wording in `Prompts.xcstrings` and store the chosen key with a run. The model can suggest a typed result, and Swift can decide what it means for the app. If I change a prompt, I can replay the same inputs and see whether the model chose a different tool or wrote a better caption. Foundation Models reports token usage, which I can track as a measure of work. A tool result and a saved draft are still separate events. [Apple’s prompt versioning guide](https://developer.apple.com/documentation/foundationmodels/updating-prompts-for-new-model-versions) · [Apple Foundation Models](https://developer.apple.com/documentation/foundationmodels/)

The useful part of an agent is what the next person can pick up. A good handoff makes that visible.
