import Link from 'next/link';
import Image from 'next/image';
import { ReactNode } from 'react';
import LensSections from '@/components/lens-sections';
import MediumPreviews from '@/components/medium-previews';
import { getRecentPosts } from '@/lib/posts';

const mono = 'font-mono text-xs uppercase tracking-[0.08em] text-tertiary';
const panelTitle = 'text-4xl font-bold leading-none tracking-[-0.035em] sm:text-5xl';
const phone = 'h-[420px] w-[200px] shrink-0 rounded-[26px] object-cover object-top';
const button = 'inline-flex min-h-11 items-center rounded-xl px-4 text-sm font-semibold no-underline';

function Chapter({ id, kicker, status, children }: { id: string; kicker: string; status: ReactNode; children: ReactNode }) {
  return (
    <article id={id} className="scroll-mt-24 pb-20 pt-2">
      <div className={`mb-3.5 flex flex-wrap justify-between gap-2 ${mono}`}>
        <span>{kicker}</span>
        <span>{status}</span>
      </div>
      {children}
    </article>
  );
}

function Panel({ className, children }: { className: string; children: ReactNode }) {
  return <div className={`grid grid-cols-1 items-center gap-8 rounded-[26px] p-6 sm:p-12 md:grid-cols-2 ${className}`}>{children}</div>;
}

function Shot({ src, alt, className = phone, width = 460, height = 1000 }: { src: string; alt: string; className?: string; width?: number; height?: number }) {
  return <Image src={src} alt={alt} width={width} height={height} className={className} />;
}

function Clip({ src, poster, label }: { src: string; poster: string; label: string }) {
  return <video src={src} poster={poster} controls muted playsInline preload="none" aria-label={label} className={`${phone} bg-black`} />;
}

function ComingNext({ label, title, className, children }: { label: string; title: string; className: string; children: ReactNode }) {
  return (
    <section aria-label={label} className={`mt-4 rounded-[26px] p-6 sm:p-10 ${className}`}>
      <p className="font-mono text-xs uppercase tracking-widest">{label}</p>
      <p className="mt-2 text-2xl font-bold tracking-tight sm:text-3xl">{title}</p>
      {children}
    </section>
  );
}

const nextShot = 'h-[300px] w-auto shrink-0 rounded-[22px]';

const breakline = (
  <Chapter
    id="breakline"
    kicker="movement · gym · meals"
    status={<a href="https://apps.apple.com/us/app/breakline-surf/id6785873182" className="text-[#1C7A3F] no-underline">● 1.10 on the app store</a>}
  >
    <Panel className="bg-[#DDE8F2] text-[#16161A]">
      <div>
        <p className="font-mono text-xs uppercase tracking-widest text-[#34404D]">Breakline</p>
        <p className={`${panelTitle} mt-3`}>From the surf<br />to the gym.</p>
        <p className="mt-4 max-w-md text-lg leading-relaxed text-[#34404D]">I started Breakline for my own surfing while recovering from a broken back. It reads movement from a clip and can replay it on a robot, turning a fleeting moment into something you can study.</p>
        <p className="mt-4 max-w-md leading-relaxed text-[#34404D]">The Gym work also explores meals and an on-device assistant: a trainer&apos;s plan, a photo of a plate, and questions about what comes next. Meal preparation and recipe ideas are part of the continuing exploration.</p>
        <p className="mt-3 text-sm text-[#34404D]">Movement capture shown here uses a drawn sample. Meal and assistant capabilities vary by build.</p>
        <a href="/showcase/#breakline-surf" className={`${button} mt-5 bg-[#16161A] text-white`}>Explore Breakline</a>
      </div>
      <div className="flex flex-wrap justify-center gap-4">
        <Clip src="/home/breakline-robot.mp4" poster="/home/breakline-robot.webp" label="Breakline robot replay of a surf pop-up" />
        <Shot src="/home/breakline-home.webp" alt="Breakline home: surf, skate, golf and tennis" />
      </div>
    </Panel>
    <ComingNext label="Coming next · 1.11 in App Review" title="A reading in seconds." className="border border-[#C9D8E6] bg-[#F1F6FA] text-[#16161A]">
      <div className="mt-5 grid gap-6">
        <div className="max-w-2xl">
          <ul className="grid gap-3 leading-relaxed text-[#34404D]">
            <li><strong className="text-[#16161A]">A measured reading from the demo,</strong> in about 3.6 seconds from the tap.</li>
            <li><strong className="text-[#16161A]">Share the robot replay as a video,</strong> without giving Breakline access to Photos.</li>
            <li><strong className="text-[#16161A]">A ball path drawn only when the detector confirms the ball.</strong></li>
          </ul>
          <p className="mt-4 text-sm text-[#34404D]">Still in progress and not released: 1.11 is waiting for App Review. iPhone simulator captures from 3 December 2026, with the built-in demo and drawn figures.</p>
          <a href="/showcase/#breakline-next" className="mt-3 inline-block text-sm text-[#16161A] underline underline-offset-4">See what is coming in the showcase →</a>
        </div>
        <div className="flex gap-3 overflow-x-auto pb-2">
          <Shot src="/showcase/img/breakline-next-reading.webp" alt="Breakline cover drive demo measured at contact: elbow 141 degrees, front knee 156 degrees" width={764} height={1000} className={nextShot} />
          <Shot src="/showcase/img/breakline-next-ball-path.webp" alt="Breakline follow-through with the ball path the detector confirmed" width={764} height={1000} className={nextShot} />
          <Shot src="/showcase/img/breakline-next-robot.webp" alt="Breakline robot replay of a drawn surf pop-up, with a share button" className={nextShot} />
        </div>
      </div>
    </ComingNext>
  </Chapter>
);

const glint = (
  <Chapter id="glint" kicker="trading · live activities" status="in development">
    <Panel className="bg-[#16161A] text-[#F7F7F4]">
      <div className="flex flex-wrap justify-center gap-4">
        <Shot src="/home/glint-island.webp" alt="Glint showing a sample trade in the Dynamic Island" />
        <Shot src="/home/glint-lock.webp" alt="Glint showing a sample trade on the Lock Screen" className="h-[420px] w-[200px] shrink-0 rounded-[26px] object-cover object-bottom" />
      </div>
      <div>
        <p className={panelTitle}>Rules first,<br />then the trade.</p>
        <p className="mt-4 max-w-md leading-relaxed text-[#C8C8D0]">
          TradeShot and Glint are my customizable tools for practising trading and building better habits: a gym for trading, with space to learn through reps. I&apos;m also exploring a TradeShot Space game, where a spaceship and market targets turn the market into a world to explore. The game is in development.
        </p>
        <a href="https://tradeshot.co/tv/" className={`${button} mt-5 bg-[#F7F7F4] text-[#16161A]`}>TradeShot TV ↗</a>
      </div>
    </Panel>
  </Chapter>
);

const contour = (
  <Chapter id="contour" kicker="open source · vision · realitykit" status="mit · since 2020">
    <Panel className="bg-[var(--bg-tertiary)] text-primary">
      <div>
        <p className={panelTitle}>51 coins.<br />One photo.</p>
        <pre className="mt-5 overflow-x-auto rounded-2xl bg-[#16161A] p-5 font-mono text-[13px] leading-relaxed text-[#E8E6DF]">
          <span className="text-[#8FB4F0]">let</span> request = <span className="text-[#E8B86B]">VNDetectContoursRequest</span>(){'\n'}
          request.detectsDarkOnLight = <span className="text-[#8FB4F0]">true</span>{'\n'}
          <span className="text-[#8A8A93]">{'// then group by size, count, measure'}</span>
        </pre>
        <p className="mt-4 leading-relaxed text-secondary">
          Contour Lab started as a 2020 sample for Vision&apos;s contour request. Now it counts coins, leaves and odd shapes, measures a
          surfboard from one photo, and lays the count out as tokens on a RealityKit table. Guess first, then ask the on-device model,
          which is never allowed to say a number.
        </p>
        <a href="https://github.com/anupamchugh/iOS14VisionContourDetection" className={`${button} mt-4 bg-[#16161A] text-[#F7F7F4]`}>Explore on GitHub</a>
      </div>
      <div className="flex gap-4 overflow-x-auto pb-2">
        <Shot src="/home/contour-3d.webp" alt="51 coins as tokens on a 3D table" />
        <Shot src="/home/contour-surfboard.webp" alt="A 6 foot 2 surfboard measured from one photo" />
        <Shot src="/home/contour-leaves.webp" alt="Five leaves outlined and measured" />
        <Shot src="/home/contour-anything.webp" alt="Seven objects of any shape counted" />
      </div>
    </Panel>
  </Chapter>
);

const wearover = (
  <Chapter id="wearover" kicker="photo-first creativity · apple platforms" status={<a href="https://apps.apple.com/us/app/wearover-restyle-your-outfit/id6766553501" className="text-[#1C7A3F] no-underline">● 3.0.11 on the App Store</a>}>
    <Panel className="bg-[#E9DDD5] text-[#241C1B]">
      <div>
        <p className={mono}>Wearover</p>
        <h3 className={`${panelTitle} mt-3`}>A new look,<br />from one photo.</h3>
        <p className="mt-4 max-w-md text-lg leading-relaxed text-[#51413D]">What if you could try a different outfit without losing the photo that made you like it? Wearover starts with a picture you already have.</p>
        <ol className="mt-6 grid gap-3 text-sm leading-relaxed text-[#51413D] sm:grid-cols-3"><li><strong className="block text-[#241C1B]">01 · Choose</strong>Start with your photo.</li><li><strong className="block text-[#241C1B]">02 · Imagine</strong>Describe a new look.</li><li><strong className="block text-[#241C1B]">03 · Keep</strong>Save the result you like.</li></ol>
        <a href="https://apps.apple.com/us/app/wearover-restyle-your-outfit/id6766553501" className={`${button} mt-5 bg-[#241C1B] text-[#F8F4F0]`}>See Wearover on the App Store ↗</a>
        <p className="mt-4 text-sm"><a href="/showcase/index.html#wearover-demo" className="underline underline-offset-4">See the Wearover story →</a></p>
      </div>
      <figure className="mx-auto w-full max-w-[360px]"><Shot src="/showcase/media/wearover-kurta-candidate.webp" alt="Wearover candidate build showing a street photo beside a cream kurta redraw" className="w-full rounded-[24px] shadow-xl" width={720} height={1280} /><figcaption className="mt-3 text-sm text-[#51413D]">iPhone capture from the 3.0.8 candidate. Source photo: RDNE Stock project / Pexels.</figcaption></figure>
    </Panel>
    <ComingNext label="Coming next · 3.0.12 in App Review" title="Lens: Capture, Adjust, Result, Draw." className="border border-[#DCCBC0] bg-[#F6EEE9] text-[#241C1B]">
      <p className="mt-3 max-w-2xl leading-relaxed text-[#51413D]">Wearover 3.0.11 is on the App Store for iPhone, Mac and Apple Vision Pro. Version 3.0.12, waiting for App Review on all three, brings a lens row: pick a lens to capture, adjust with a suggested prompt, compare the result, or draw on the garment. Image Playground runs only after you confirm a redraw.</p>
      <figure className="mt-5">
        <Shot src="/showcase/img/wearover-lens-mockup.webp" alt="Design mockup of the Wearover Lens release: Capture, Adjust, Result and Draw screens" width={2017} height={700} className="w-full rounded-2xl" />
        <figcaption className="mt-2 text-sm text-[#51413D]">Design mockup, not an app screen. Not released yet.</figcaption>
      </figure>
    </ComingNext>
  </Chapter>
);

const screenRoom = (
  <Chapter id="screenroom" kicker="iphone + mac" status="live · remote is open source">
    <Panel className="bg-[#2A1414] text-[#F7F2EE]">
      <div>
        <p className={panelTitle}>Screen Room.</p>
        <p className="mt-4 max-w-md leading-relaxed text-[#E2CFC8]">
          What to watch next, from what you already browse. Recaps that stop where you stopped, and a comic of the plot drawn on the
          device. Screen Room Remote drives a Fire TV from the Mac.
        </p>
        <a href="https://github.com/anupamchugh/ScreenRoomRemote" className={`${button} mt-5 bg-[#F7F2EE] text-[#2A1414]`}>Remote on GitHub ↗</a>
      </div>
      <div className="flex flex-wrap justify-center gap-4">
        <Shot src="/home/screenroom-home.webp" alt="Screen Room home" />
        <Shot src="/home/screenroom-comic.webp" alt="Screen Room comic recap" />
      </div>
    </Panel>
  </Chapter>
);

const studioItems = [
  { src: '/home/feedloom-duo.webp', alt: 'Feedloom unfolded on iPhone Duo', name: 'Feedloom', line: 'save this, find the thread. On iPhone Duo.', w: 1200, h: 844 },
  { src: '/showcase/media/diwali-before-after.jpg', alt: 'Wearover before and after a festive shirt', name: 'Wearover 3.0', line: 'a new look from one photo. On the App Store.', w: 720, h: 1280 },
  { src: '/home/quorion-reveal.webp', alt: 'Quorion telling one player their role', name: 'Quorion', line: "a storyteller's table for social deduction nights.", w: 460, h: 1000 },
  { src: '/gallery/studio/trayce-01-trip.webp', alt: 'Trayce trip screen', name: 'Trayce', line: 'the newest booking copy wins. Open source.', w: 460, h: 1000 },
];

const studio = (
  <Chapter id="studio" kicker="more from the studio" status={<a href="https://getalcor.com/" className="text-tertiary">all on getalcor.com ↗</a>}>
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {studioItems.map((item) => (
        <figure key={item.name}>
          <Shot src={item.src} alt={item.alt} width={item.w} height={item.h} className="h-[280px] w-full rounded-2xl border border-border object-cover object-left-top" />
          <figcaption className="mt-2 text-sm"><strong className="text-primary">{item.name}</strong> <span className="text-secondary">· {item.line}</span></figcaption>
        </figure>
      ))}
    </div>
    <figure className="mt-4">
      <Shot src="/home/checkmate-board.webp" alt="Checkmate Academy redesign, the full flow in dark and light" width={1600} height={1066} className="w-full rounded-2xl" />
      <figcaption className="mt-2 text-sm"><strong className="text-primary">Checkmate Academy</strong> <span className="text-secondary">· the redesign, every screen in dark and light.</span></figcaption>
    </figure>
  </Chapter>
);

const demos = (
  <Chapter id="demos" kicker="demos · hands, pictures, places" status="tap a video to play">
    <ul className="flex snap-x snap-mandatory gap-4 overflow-x-auto pb-3" aria-label="Demos, scroll sideways">
      <li className="w-[200px] shrink-0 snap-start">
        <Clip src="/home/rifflet.mp4" poster="/home/rifflet-poster.webp" label="Rifflet: playing piano with a hand pose" />
        <p className="mt-2 text-sm"><strong className="text-primary">Rifflet</strong> <span className="text-secondary">· play the piano with your hand in the air. Live on iPhone and Mac.</span></p>
      </li>
      <li className="w-[200px] shrink-0 snap-start">
        <Clip src="/home/folio.mp4" poster="/home/folio-poster.webp" label="Folio: the on-device model choosing which app gets a picture" />
        <p className="mt-2 text-sm"><strong className="text-primary">Folio</strong> <span className="text-secondary">· the on-device model picks which app a picture goes to. Prototype.</span></p>
      </li>
      <li className="w-[236px] shrink-0 snap-start">
        <Shot src="/home/vision-swipe.gif" alt="Swiping cards with a hand gesture using Vision hand pose" width={309} height={550} className="h-[420px] w-[236px] rounded-[26px] object-cover" />
        <p className="mt-2 text-sm"><strong className="text-primary">Vision swipe</strong> <span className="text-secondary">· Tinder-style swipes with your hand, from 2020. <a href="https://github.com/anupamchugh/iOS14VisionHandPose">29 stars</a>.</span></p>
      </li>
      <li className="w-[236px] shrink-0 snap-start">
        <Shot src="/home/pencilkit-mnist.gif" alt="Digits drawn on a PencilKit canvas, each recognised by a Core ML model" width={269} height={480} className="h-[420px] w-[236px] rounded-[26px] object-cover object-top" />
        <p className="mt-2 text-sm"><strong className="text-primary">PencilKit + Core ML</strong> <span className="text-secondary">· draw a digit and an MNIST model on the phone reads it, from 2019. <a href="https://iosdevie.substack.com/p/pencilkit-coreml-ios13">Post</a> · <a href="https://github.com/anupamchugh/iowncode/tree/master/iOSPencilKitCoreMLMNIST">code</a>.</span></p>
      </li>
      <li className="w-[200px] shrink-0 snap-start">
        <Clip src="/home/headset-tilt.mp4" poster="/home/headset-tilt-poster.webp" label="Headphone tilt: tilting your head to vote yay or nay, under a RealityKit face mask" />
        <p className="mt-2 text-sm"><strong className="text-primary">Headphone tilt</strong> <span className="text-secondary">· tilt your head to vote yay or nay. Headphone motion plus a RealityKit face mask, from 2023.</span></p>
      </li>
      <li className="w-[200px] shrink-0 snap-start">
        <Clip src="/home/cloth-segmentation.mp4" poster="/home/cloth-segmentation-poster.webp" label="Clothes segmentation: a photo, then only the dress in colour, then the model's mask" />
        <p className="mt-2 text-sm"><strong className="text-primary">Clothes segmentation</strong> <span className="text-secondary">· a Core ML model picks out the clothes in a photo, from 2022. Photo: Unsplash.</span></p>
      </li>
      <li className="w-[340px] shrink-0 snap-start">
        <Shot src="/home/pastport.webp" alt="Pastport answering from Safari history on the Mac" width={812} height={1000} className="h-[420px] w-[340px] rounded-[26px] object-cover object-top" />
        <p className="mt-2 text-sm"><strong className="text-primary">Pastport</strong> <span className="text-secondary">· answers from your own Safari history, on the Mac.</span></p>
      </li>
      <li className="w-[560px] shrink-0 snap-start">
        <Shot src="/home/orbits-duo.webp" alt="Find Common Ground unfolded on iPhone Duo with its tools sheet" width={1400} height={984} className="h-[420px] w-[560px] rounded-[26px] object-cover" />
        <p className="mt-2 text-sm"><strong className="text-primary">Find Common Ground</strong> <span className="text-secondary">· plans a meetup, and shows which tools it used. On iPhone Duo.</span></p>
      </li>
    </ul>
  </Chapter>
);

const newsletters = [
  { name: 'Coffee Bytes', href: 'https://medium.com/@coffee_bytes', line: 'putting other writers in front of readers, on Medium' },
  { name: 'Big Tech', href: 'https://thebigtech.substack.com', line: 'what the big platforms are really doing' },
  { name: 'Humor Bytes', href: 'https://humorbytes.substack.com', line: 'tech satire' },
  { name: 'iOSDevie', href: 'https://iosdevie.substack.com', line: 'iOS tutorials: SwiftUI, Core ML, Vision and ARKit' },
];

function Writing() {
  const posts = getRecentPosts(5);
  return (
    <section id="writing" className="scroll-mt-24 border-t border-border pb-20 pt-8">
      <div className="grid gap-9 md:grid-cols-2">
        <div>
          <h2 className="text-4xl font-bold leading-tight tracking-[-0.03em] text-primary">Notes along the way.</h2>
          <p className="mt-3 leading-relaxed text-secondary">
            Over 1 million views on Medium, a few Hacker News front pages, the Coffee Bytes newsletter, and Better Programming, which I
            edited from 2021 to 2023.
          </p>
          <p className="mt-3 flex flex-wrap gap-4 text-sm">
            <a href="https://anupamchugh.medium.com">Medium ↗</a>
            <Link href="/agent-journal/">Agent journal</Link>
          </p>
          <div className="mt-6 grid gap-3 sm:grid-cols-2">
            {newsletters.map((n) => (
              <a key={n.name} href={n.href} className="rounded-2xl border border-border p-4 no-underline hover:border-[var(--fg-subtle)]">
                <strong className="block text-primary">{n.name} ↗</strong>
                <span className="mt-1 block text-sm leading-snug text-secondary">{n.line}</span>
              </a>
            ))}
          </div>
        </div>
        <ul>
          {posts.map((post) => (
            <li key={post.slug} className="border-b border-border">
              <Link href={`/posts/${post.slug}/`} className="block py-4 font-medium text-primary no-underline hover:underline">
                {post.title}
              </Link>
            </li>
          ))}
          <li>
            <Link href="/posts/" className="inline-flex min-h-11 items-center text-sm font-semibold">All writing →</Link>
          </li>
        </ul>
      </div>
      <MediumPreviews />
      <div className="mt-9 grid grid-cols-1 items-center gap-8 rounded-[26px] bg-[var(--bg-tertiary)] p-6 sm:p-12 md:grid-cols-2">
        <div>
          <p className={mono}>better programming · 2021–23</p>
          <p className="mt-2 text-3xl font-bold leading-tight tracking-[-0.03em] text-primary sm:text-4xl">Finding the writers before they find us.</p>
          <p className="mt-4 leading-relaxed text-secondary">
            I improved the editorial workflow at Better Programming and built MediumRSS: each day&apos;s posts across 100+ Medium topics,
            grouped by topic or author, so we could find writers and reach out faster.
          </p>
          <p className="mt-3 leading-relaxed text-secondary">Scout takes that idea further as a curation desk for open feeds.</p>
          <Link href="/posts/scout-code-ranks-apple-intelligence-explains/" className="mt-4 inline-block text-sm font-semibold underline underline-offset-4">Read about Scout · written by Claude Code →</Link>
        </div>
        <figure>
          <div className="mx-auto grid max-w-[416px] grid-cols-2 gap-4">
            <Shot src="/home/mediumrss-by-tag.webp" alt="MediumRSS listing posts grouped by topic, with sample data" className="h-auto w-full rounded-2xl" />
            <Shot src="/home/mediumrss-by-author.webp" alt="MediumRSS listing posts grouped by author, with sample data" className="h-auto w-full rounded-2xl" />
          </div>
          <figcaption className="mt-2 text-center text-[13px] text-secondary">MediumRSS (2023), shown with sample data: Medium now blocks the feed it read.</figcaption>
          <Shot src="/home/bp-preview.webp" alt="Better Publishing review list and article screen, redrawn from the app's source" width={700} height={595} className="mt-6 w-full rounded-2xl" />
          <figcaption className="mt-2 text-center text-[13px] text-secondary">Better Publishing, Zack Shapiro&apos;s editors&apos; app, redrawn from its source. Sample names.</figcaption>
        </figure>
      </div>
    </section>
  );
}

const alongCards = [
  { href: '/work/gallery/#mobey', src: '/gallery/mobey/02-customer-home-categories.webp', alt: 'MOBEY customer app with five kinds of delivery', when: '2015–17 · android and ios', name: 'MOBEY', line: 'Customer and driver apps for a Gold Coast company delivering alcohol, flowers and more. Built remotely.', w: 562, h: 1000 },
  { href: '/work/gallery/#agricx', src: '/gallery/agricx/agricx-inspection-poster.webp', alt: 'Agricx inspection report', when: '2019 · ios and android', name: 'Agricx', line: 'Crop inspection: photograph a sample, then count, size and grade it.', w: 562, h: 1000 },
  { href: '/work/gallery/#journaldev', src: '/screenshots/career-journey/journaldev-playstore.png', alt: 'JournalDev on the Play Store', when: '2015–18 · android', name: 'JournalDev', line: 'The Android app: 4.4 stars, 10K+ downloads.', w: 1992, h: 1424 },
];

const along = (
  <section id="along" className="scroll-mt-24 border-t border-border pb-20 pt-8">
    <h2 className="text-4xl font-bold leading-tight tracking-[-0.03em] text-primary">Along the way.</h2>
    <p className="mt-3 text-secondary">Dourier, a courier MVP with friends, was my first app. Movie Reviews, an Android app on RSS feeds, was my second.</p>
    <div className="mt-6 grid gap-4 md:grid-cols-3">
      {alongCards.map((card) => (
        <Link key={card.name} href={card.href} className="flex flex-col gap-2.5 rounded-[20px] bg-[var(--bg-tertiary)] p-5 no-underline">
          <Shot src={card.src} alt={card.alt} width={card.w} height={card.h} className="h-60 w-full rounded-xl object-cover object-left-top" />
          <span className="font-mono text-xs text-tertiary">{card.when}</span>
          <strong className="text-lg text-primary">{card.name}</strong>
          <span className="text-sm leading-relaxed text-secondary">{card.line}</span>
        </Link>
      ))}
    </div>
    <Link href="/work/gallery/" className="mt-4 inline-flex min-h-11 items-center text-sm font-semibold">The whole gallery →</Link>
  </section>
);

const selectedProjects = [
  {
    name: 'Ticknote',
    description: 'A market desk for questions, charts and session replay. Explore the Ticknote 4 concept.',
    href: '/showcase/index.html#ticknote-4',
    image: '/showcase/media/ticknote4-mockup-poster.jpg',
    theme: 'bg-[#16231e] text-[#f0f9ed]',
  },
  {
    name: 'Orbits',
    description: 'Find a place to meet and make a plan together.',
    href: 'https://apps.apple.com/us/app/orbits-find-common-ground/id6759101340',
    image: '/showcase/media/orbits-agents-race-poster.jpg',
    theme: 'bg-[#e2e7fd] text-[#172349]',
  },
  {
    name: 'Feedloom',
    description: 'A reading library for the links, stories and threads you want to keep.',
    href: '/showcase/index.html#feedloom',
    image: '/home/feedloom-duo.webp',
    theme: 'bg-[#e9e4fa] text-[#271e45]',
  },
  {
    name: 'Folio',
    description: 'A prototype that uses an on-device model to route a photo to the right app.',
    href: '#demos',
    image: '/home/folio-poster.webp',
    theme: 'bg-[#f3e9dc] text-[#37271a]',
  },
  {
    name: 'Breakline',
    description: 'Movement analysis and a development preview of meal planning, photo check-ins and shopping.',
    href: '/showcase/index.html#breakline-meals',
    image: '/showcase/img/breakline-next-reading.webp',
    theme: 'bg-[#dde8f2] text-[#1c334b]',
  },
  {
    name: 'Wearover in one chat',
    description: 'A full-screen try-on mockup with tags that point to the part of the photo you want to change.',
    href: '/wearover-demo/previews.html#garage',
    image: '/wearover-demo/previews/garage_one_chat_mockup.jpg',
    theme: 'bg-[#f3dfe3] text-[#431d30]',
  },
  {
    name: 'Seven app ideas',
    description: 'One new idea for each of seven apps, as mockups you can use in the browser. All data is made up.',
    href: '/seven-apps/index.html',
    image: '/home/seven-apps.webp',
    theme: 'bg-[#d9dcda] text-[#17191a]',
    wide: true,
  },
];

export default function HomePage() {
  const recentPosts = getRecentPosts(3);
  return (
    <div className="mx-auto max-w-6xl px-4 sm:px-6">
      <section className="grid gap-8 pb-12 pt-10 sm:pb-16 sm:pt-16 lg:grid-cols-[1fr_0.84fr] lg:items-center lg:gap-16">
        <div>
          <h1 className="text-5xl font-bold leading-[0.98] tracking-[-0.065em] text-primary sm:text-7xl">Anupam Chugh</h1>
          <p className="mt-5 max-w-md text-xl leading-snug text-secondary sm:text-2xl">
            I build apps for Apple platforms and write about how they work.
          </p>
          <nav aria-label="On this page" className="mt-5 flex flex-wrap gap-x-6 gap-y-1 text-sm font-semibold">
            <a href="#selected-projects" className="inline-flex min-h-11 items-center">Projects ↓</a>
            <a href="#latest-writing" className="inline-flex min-h-11 items-center">Writing ↓</a>
            <Link href="/resume/" className="inline-flex min-h-11 items-center">Résumé →</Link>
            <Link href="/about/" className="inline-flex min-h-11 items-center">About →</Link>
          </nav>
        </div>
        <a href="/showcase/index.html#wearover-demo" className="group overflow-hidden rounded-[24px] bg-[#171922] text-white no-underline hover:text-white">
          <Image src="/showcase/media/diwali-before-after.jpg" alt="" width={720} height={1280} priority className="aspect-[16/9] w-full object-cover object-[center_42%]" />
          <div className="flex items-center justify-between gap-4 px-5 py-4 sm:px-6">
            <div>
              <h2 className="text-xl font-semibold text-white">Wearover</h2>
              <p className="mt-1 text-sm text-[#c9cbd5]">Virtual try-on, from the app to the studio previews.</p>
            </div>
            <span aria-hidden="true" className="text-xl group-hover:translate-x-1 motion-safe:transition-transform">↗</span>
          </div>
        </a>
      </section>

      <section id="latest-writing" className="scroll-mt-24 border-y border-border py-8 sm:py-10" aria-labelledby="latest-writing-title">
        <div className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-2">
          <h2 id="latest-writing-title" className="text-3xl font-bold tracking-tight text-primary">Latest writing</h2>
          <Link href="/posts/" className="inline-flex min-h-11 items-center text-sm font-semibold">All writing →</Link>
        </div>
        <ul className="mt-3 grid gap-3 sm:grid-cols-3">
          {recentPosts.map((post) => (
            <li key={post.slug}>
              <Link href={`/posts/${post.slug}/`} className="block h-full rounded-2xl border border-border p-4 font-medium text-primary no-underline hover:underline hover:underline-offset-4">
                {post.title}
              </Link>
            </li>
          ))}
        </ul>
      </section>

      <section id="selected-projects" className="scroll-mt-24 py-10 sm:py-16" aria-labelledby="selected-projects-title">
        <div className="mb-5 flex flex-wrap items-baseline justify-between gap-x-6 gap-y-2">
          <h2 id="selected-projects-title" className="text-3xl font-bold tracking-tight text-primary">Selected projects</h2>
          <a href="/showcase/index.html" className="inline-flex min-h-11 items-center text-sm font-semibold">Full showcase →</a>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {selectedProjects.map((project) => (
            <a key={project.name} href={project.href} className={`group flex flex-col overflow-hidden rounded-[20px] no-underline ${project.theme} ${project.wide ? 'sm:col-span-2 lg:col-span-3' : ''}`}>
              <Image src={project.image} alt="" width={project.wide ? 1388 : 640} height={project.wide ? 412 : 360} className={`aspect-[16/10] w-full object-cover ${project.wide ? 'object-left-top sm:aspect-[1388/412]' : 'object-top'}`} />
              <div className="flex-1 p-5">
                <h3 className="text-xl font-semibold text-inherit group-hover:underline group-hover:underline-offset-4">{project.name} <span aria-hidden="true">↗</span></h3>
                <p className="mt-2 text-sm leading-relaxed">{project.description}</p>
              </div>
            </a>
          ))}
        </div>
        <p className="mt-6 flex flex-wrap gap-x-6 gap-y-1 text-sm font-semibold">
          <a href="https://getalcor.com/" className="inline-flex min-h-11 items-center">Alcor studio ↗</a>
          <a href="https://macit.work/" className="inline-flex min-h-11 items-center">MacItWork ↗</a>
        </p>
      </section>

      <LensSections
        tiles={[
          { id: 'wearover', label: 'Wearover', src: '/showcase/media/diwali-before-after.jpg' },
          { id: 'breakline', label: 'Breakline', src: '/home/breakline-robot.webp' },
          { id: 'glint', label: 'Glint', src: '/home/glint-island.webp' },
          { id: 'contour', label: 'Contour Lab', src: '/home/contour-3d.webp' },
          { id: 'screenroom', label: 'Screen Room', src: '/home/screenroom-comic.webp' },
          { id: 'studio', label: 'Studio', src: '/home/quorion-reveal.webp' },
          { id: 'demos', label: 'Demos', src: '/home/rifflet-poster.webp' },
          { id: 'writing', label: 'Writing', src: '/home/mediumrss-by-tag.webp' },
          { id: 'along', label: '2015–19', src: '/gallery/mobey/02-customer-home-categories.webp' },
        ]}
        sections={[
          { id: 'wearover', lenses: ['ios', 'product'], node: wearover },
          { id: 'breakline', lenses: ['ios', 'product'], node: breakline },
          { id: 'glint', lenses: ['ios'], node: glint },
          { id: 'contour', lenses: ['ios'], node: contour },
          { id: 'screenroom', lenses: ['ios', 'product'], node: screenRoom },
          { id: 'studio', lenses: ['ios', 'product'], node: studio },
          { id: 'demos', lenses: ['ios', 'product'], node: demos },
          { id: 'writing', lenses: ['writer'], node: <Writing /> },
          { id: 'along', lenses: ['android', 'product'], node: along },
        ]}
      />

      <p className="border-t border-border py-8 text-sm text-tertiary">Off the clock: surfing, chess, cricket, table tennis, board games, films. <Link href="/photos/" className="underline underline-offset-4">Photos →</Link></p>
    </div>
  );
}
