import { Metadata } from 'next';
import Image from 'next/image';
import Link from 'next/link';
import WorkGrid from '@/components/work-grid';

export const metadata: Metadata = {
  title: 'work',
  description: 'Apps on the App Store, code on GitHub, and the client apps from before.',
};

const projects = [
  {
    name: 'Wearover',
    title: 'Try a change before keeping it',
    description: 'Wearover lets people restyle their own photos. The Studio mockup brings the photo picker, edit controls, and before-and-after review into one workspace.',
    image: '/showcase/img/wearover4-core-canvas.webp',
    width: 1376,
    height: 768,
    imageLabel: 'Design mockup',
    href: '/showcase/index.html#wearover-demo',
  },
  {
    name: 'Rifflet',
    title: 'Play with your hands in the air',
    description: 'Rifflet uses hand tracking to turn gestures into notes. The Make screen brings music creation and practice into the same app.',
    image: '/showcase/img/rifflet-make-dark.webp',
    width: 506,
    height: 1100,
    imageLabel: 'App capture',
    href: '/showcase/index.html#rifflet',
  },
  {
    name: 'DocPolish',
    title: 'Review each suggested edit',
    description: 'DocPolish proposes changes on device and shows what each edit is based on. Writers choose which suggestions to keep.',
    image: '/showcase/img/docpolish-review-dark.webp',
    width: 650,
    height: 500,
    imageLabel: 'Review preview',
    href: '/showcase/index.html#docpolish-preview',
  },
  {
    name: 'Orbits',
    title: 'See how everyone gets to the meetup',
    description: 'Interactive agents follow walking, cab, and metro routes on a shared map so people can compare how a meetup comes together.',
    image: '/showcase/img/orbits-agents-map.webp',
    width: 506,
    height: 1100,
    imageLabel: 'Debug prototype',
    href: '/showcase/index.html#orbits-agents',
    store: 'https://apps.apple.com/us/app/orbits-find-common-ground/id6759101340',
  },
];

export default function WorkPage() {
  return (
    <div className="mx-auto max-w-6xl px-4 pb-16 pt-28 sm:px-6">
      <h1 className="text-5xl font-bold leading-none tracking-[-0.04em] text-primary sm:text-6xl">Work.</h1>
      <p className="mt-4 max-w-2xl text-lg leading-relaxed text-secondary">
        Apps for editing, learning, and planning, from early prototypes to App Store releases.
      </p>

      <section className="mb-12 mt-8 grid gap-5 md:grid-cols-2" aria-label="Featured projects">
        {projects.map((project) => (
          <article key={project.name} className="overflow-hidden rounded-3xl border border-border">
            <figure className="relative m-0 flex h-64 justify-center overflow-hidden bg-[#181b25] sm:h-72">
              <Image
                src={project.image}
                alt=""
                width={project.width}
                height={project.height}
                sizes="(min-width: 768px) 45vw, 100vw"
                className="h-full w-full object-contain"
              />
              <figcaption className="absolute bottom-3 left-3 rounded-md bg-[#10121a] px-2.5 py-1 text-xs text-white">
                {project.imageLabel}
              </figcaption>
            </figure>
            <div className="space-y-2 p-5 sm:p-6">
              <h2 className="text-xl font-semibold text-primary">{project.name}</h2>
              <p className="text-lg font-medium text-primary">{project.title}</p>
              <p className="max-w-prose text-sm leading-relaxed text-secondary">{project.description}</p>
              <div className="flex flex-wrap gap-x-5">
                {'store' in project && project.store && (
                  <a href={project.store} className="inline-flex min-h-11 items-center text-sm font-semibold underline-offset-4 hover:underline">
                    {project.name} on the App Store
                  </a>
                )}
                <Link href={project.href} className="inline-flex min-h-11 items-center text-sm font-semibold underline-offset-4 hover:underline">
                  {'store' in project ? 'See the map prototype' : `Explore ${project.name}`} <span aria-hidden="true" className="ml-1">→</span>
                </Link>
              </div>
            </div>
          </article>
        ))}
      </section>

      <h2 className="mb-4 text-2xl font-semibold text-primary">All projects</h2>
      <WorkGrid />

      <p className="mt-10 text-sm text-secondary">
        Screens from 2015 to 2019 are in the <Link href="/work/gallery/">work gallery</Link>. Every app with its store link is on the{' '}
        <Link href="/apps/">apps page</Link>. What my coding agents changed, and who checked it, is in the{' '}
        <Link href="/agent-journal/">agent journal</Link>.
      </p>
    </div>
  );
}
