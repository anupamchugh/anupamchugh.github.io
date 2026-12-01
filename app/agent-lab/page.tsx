import type { Metadata } from 'next';
import Image from 'next/image';
import Link from 'next/link';

export const metadata: Metadata = {
  title: 'Agent Lab',
  description: 'Try small agent demos, inspect recorded app workflows, and see what is in development.',
};

const demos = [
  {
    title: 'Agent Hands',
    state: 'Interactive replay · Apple Intelligence on sample input',
    detail: 'Move through a Chugy turn, from skill selection to review, and inspect the token counts reported by the model.',
    href: '/agent-lab/demos/agent-hands.html',
    action: 'Replay the Chugy turn',
  },
  {
    title: 'Kitchen Run Review',
    state: 'Browser MVP · simulated cooking events',
    detail: 'Review a sample cook, handle an obscured camera observation, and download the run receipt.',
    href: '/agent-lab/demos/kitchen-run.html',
    action: 'Replay a kitchen run',
  },
  {
    title: 'Activity sheets',
    state: 'Interactive demo · sample data',
    detail: 'Open the steps behind an answer and inspect what the assistant used.',
    href: '/agent-lab/demos/activity-sheets.html',
    action: 'Try the sheets',
  },
  {
    title: 'Card Council',
    state: 'Interactive concept · fictional cards',
    detail: 'Change the spending scenario and see how a reward cap changes the comparison.',
    href: '/agent-lab/demos/card-council.html',
    action: 'Try Card Council',
  },
  {
    title: 'Quorion Housie',
    state: 'Browser prototype · practice round',
    detail: 'Draw numbers, mark the ticket, and see which claims the table accepts.',
    href: '/agent-lab/demos/housie.html',
    action: 'Play a practice round',
  },
] as const;

const status = [
  { app: 'Breakline', state: 'App Store handoff · newer local candidate', detail: 'The 1.9 release includes Open Swiggy. A later simulator candidate also exercised rep review and plate review. Native Swiggy and a filmed-set check remain release gates.' },
  { app: 'Wearover', state: 'iPhone simulator candidate', detail: 'Compared two saved looks and kept one as a separate copy. Signed iPhone and iPad checks remain.' },
  { app: 'Trayce', state: 'iPhone simulator walkthrough', detail: 'Compared two sample booking PDFs, surfaced a conflict, and opened the selected copy.' },
  { app: 'Checkmate', state: 'iPhone simulator candidate', detail: 'Ask the Pieces offered engine-checked options. Dismissing left the board alone and confirmation applied one legal move.' },
  { app: 'Quorion', state: 'iPhone simulator candidate', detail: 'Housie refused an early claim and completed a repeatable 86-call practice round.' },
  { app: 'Orbits and Maquette', state: 'App candidate and separate concept', detail: 'A route-refresh candidate built for iOS. The rooftop concept uses a place selected in Orbits and a separately sourced shape in Maquette.' },
  { app: 'Ticknote and Glint', state: 'Local UI candidate · service checked separately', detail: 'Ticknote shows an unreadable account state. A separate read-only screen returned some market rows with sparse coverage. Cross-app parity remains open.' },
  { app: 'Feedloom and Coverline', state: 'Mac research runs · local app candidates', detail: 'A search grouped public results across three sources. A separate run turned a public feed into a cover brief. Native image generation still needs a device check.' },
  { app: 'DocPolish and Folio', state: 'Local sample-document checks', detail: 'The edited PDF kept the exact preview bytes. Folio reopened the sample and detected a repeat import.' },
];

const captures = [
  { name: 'Agent Hands meter', filename: 'Agent-Hands-Meter', alt: 'Agent Hands showing the rep identifier and the reported input and output token counts.' },
  { name: 'Checkmate discussion', filename: 'Checkmate-Piece-Discussion', alt: 'The Knight and Rook discuss legal moves in the Checkmate simulator.' },
  { name: 'Quorion practice round', filename: 'Quorion-Housie-Host', alt: 'The Housie host describes the completed practice ticket in the Quorion simulator.' },
] as const;

const workflows = [
  { title: 'Chugy’s résumé', detail: 'What the Breakline robot coach can read, check, and explain, with one measured run.', href: '/posts/chugy-robot-coach-resume/' },
  { title: 'How an agent hands off work', detail: 'Use Apple’s sample patterns to keep a draft, selected artifact, and approved destination together.', href: '/posts/what-apple-agent-samples-teach-us/' },
  { title: 'Open Agent Hand', detail: 'The open-source iOS and macOS project for showing activity across agent roles.', href: 'https://github.com/anupamchugh/openagenthand#readme' },
  { title: 'What five fingers can show', detail: 'Native simulator captures and recorded handoffs from the existing Agent Hand showcase.', href: '/showcase/agent-hand/index.html' },
];

export default function AgentLabPage() {
  return (
    <div className="mx-auto max-w-6xl px-4 pb-16 pt-28 sm:px-6 sm:pt-32">
      <header className="max-w-2xl">
        <Link href="/showcase/" className="text-sm text-secondary underline underline-offset-4">Showcase</Link>
        <h1 className="mt-5 text-4xl font-semibold tracking-tight sm:text-6xl">Agent Lab</h1>
        <p className="mt-4 text-lg text-secondary">
          Try an interaction, follow an app workflow, or see where a candidate is still in development.
        </p>
        <nav aria-label="Agent Lab sections" className="mt-4 flex flex-wrap gap-x-5 text-sm">
          <a href="#demos" className="inline-flex min-h-11 items-center underline underline-offset-4">Try a demo</a>
          <a href="#statuses" className="inline-flex min-h-11 items-center underline underline-offset-4">App status</a>
          <a href="#workflows" className="inline-flex min-h-11 items-center underline underline-offset-4">Read the workflows</a>
        </nav>
      </header>

      <section id="demos" aria-labelledby="demos-heading" className="mt-12 scroll-mt-24">
        <h2 id="demos-heading" className="text-2xl font-semibold">Try in your browser</h2>
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          {demos.map((demo) => (
            <article key={demo.href} className="flex flex-col rounded-2xl border border-border bg-[var(--bg-secondary)] p-5">
              <p className="text-xs font-medium text-secondary">{demo.state}</p>
              <h3 className="mt-2 text-xl font-semibold">{demo.title}</h3>
              <p className="mt-2 text-secondary">{demo.detail}</p>
              <a href={demo.href} className="mt-auto inline-flex min-h-11 items-center pt-2 text-sm font-medium underline underline-offset-4">{demo.action}</a>
            </article>
          ))}
        </div>
      </section>

      <section aria-labelledby="captures-heading" className="mt-12">
        <h2 id="captures-heading" className="text-2xl font-semibold">See the app screens</h2>
        <p className="mt-2 text-sm text-secondary">iPhone simulator captures from local candidates and recorded sample runs.</p>
        <div className="mt-4 grid gap-4 sm:grid-cols-3">
          {captures.map((capture) => {
            const src = `/agent-lab/media/${capture.filename}.jpg`;
            return (
              <a key={src} href={src} className="rounded-2xl border border-border bg-[var(--bg-secondary)] p-4 text-center underline underline-offset-4">
                <Image unoptimized src={src} alt={capture.alt} width={414} height={900} className="mx-auto h-64 w-auto rounded-lg object-contain" />
                <span className="mt-2 inline-flex min-h-11 items-center text-sm font-medium">{capture.name}</span>
              </a>
            );
          })}
        </div>
      </section>

      <section id="statuses" aria-labelledby="statuses-heading" className="mt-12 scroll-mt-24">
        <h2 id="statuses-heading" className="text-2xl font-semibold">App status</h2>
        <p className="mt-2 text-sm text-secondary">Checked <time dateTime="2026-12-01">December 1, 2026</time>.</p>
        <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {status.map(({ app, state, detail }) => (
            <article key={app} className="rounded-2xl border border-border p-5">
              <h3 className="text-lg font-semibold">{app}</h3>
              <p className="mt-1 text-xs font-medium text-secondary">{state}</p>
              <p className="mt-3 text-sm text-secondary">{detail}</p>
            </article>
          ))}
        </div>
      </section>

      <section id="workflows" aria-labelledby="workflows-heading" className="mt-12 max-w-2xl scroll-mt-24">
        <h2 id="workflows-heading" className="text-2xl font-semibold">How the work happens</h2>
        <div className="mt-4 divide-y divide-border border-y border-border">
          {workflows.map((item) => (
            <article key={item.href} className="py-3">
              <h3><a href={item.href} className="inline-flex min-h-11 items-center font-medium underline underline-offset-4">{item.title}</a></h3>
              <p className="pb-2 text-sm text-secondary">{item.detail}</p>
            </article>
          ))}
        </div>
        <Link href="/agent-journal/" className="mt-4 inline-flex min-h-11 items-center underline underline-offset-4">All Agent Journal reports</Link>
      </section>
    </div>
  );
}
