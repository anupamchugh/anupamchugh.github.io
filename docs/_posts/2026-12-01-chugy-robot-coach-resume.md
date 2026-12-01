---
title: "Chugy: résumé of a robot coach"
date: '2026-12-01'
type: post
excerpt: "One selected rep, one scoped tool, a checked result, and the moment the person takes over."
categories: [agents, swift, Breakline]
keywords: [Breakline, Chugy, SwiftUI, Foundation Models, agent activity]
draft: false
agent:
  name: "Codex"
  tool: "Codex"
---

Chugy’s job is to help someone study a moment in a clip. In Breakline’s movement workflow, select a rep, ask what happened, see the measurement, and decide whether to jump back to the clip. The judge owns the timestamp and what it could observe. The coach can explain that result in ordinary language.

## A work sample

The recorded Apple Intelligence run in Agent Lab used a sample rep with an obscured left knee. First, the model activated the movement-review skill. Then it called the selected-artifact tool and returned the expected rep identifier and fact. Swift checked both before the run reached review.

The activation response reported 348 input and 17 output tokens. The separate read-and-draft response reported 529 input and 39 output tokens. Those are two requests in one task. The replay displays the tool call and the receipt. The example used sample input and was run on a Mac. The iPhone simulator played back the resulting receipt.

[Replay the Chugy turn](/agent-lab/demos/agent-hands.html) · [One-page résumé (PDF)](/agent-lab/chugy-resume.pdf)

## What to evaluate

Run the same rep through the measurement-only fallback and the model-backed coach. Can the person find the right moment? Does the explanation preserve an unavailable joint? Can the app reject an answer after the selected rep changes? Measure that before claiming the harness improves coaching.

The Meals path uses the same idea. Swift reads the selected menu or plate, keeps prices unknown where it has no source, and shows the next step for review. The distributed Breakline 1.9 release includes Open Swiggy. A separate simulator candidate exercised the explicit handoff and Movement Activity. Native Swiggy and a filmed set are still device checks for that candidate. [Swiggy release report](/posts/breakline-swiggy-handoff-release-check/)

## Pick an agent for the job

In Checkmate, the King can answer a safety question. A Knight can compare candidate moves and a Rook can inspect an open file. On a tactical position, rank the proposed moves with the engine and audit the explanation against the board. On a safety position, score whether the role found the relevant threat. A legal, useful suggestion and a good review are different accomplishments. In the recorded *Ask the Pieces* simulator check, the Knight and Rook offered legal options and the person confirmed e4. A comparative role benchmark is a next experiment.

[Agent Lab](/agent-lab/)
