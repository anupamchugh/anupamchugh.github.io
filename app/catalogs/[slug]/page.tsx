import { Metadata } from 'next';
import Image from 'next/image';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { catalogs, getCatalog } from '@/lib/catalogs';

interface PageProps {
  params: Promise<{ slug: string }>;
}

export async function generateStaticParams() {
  return catalogs.map((catalog) => ({ slug: catalog.slug }));
}

export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { slug } = await params;
  const catalog = getCatalog(slug);
  if (!catalog) return { title: 'catalog not found' };
  return { title: catalog.title.toLowerCase(), description: catalog.summary };
}

export default async function CatalogPage({ params }: PageProps) {
  const { slug } = await params;
  const catalog = getCatalog(slug);
  if (!catalog) notFound();

  return (
    <div className="mx-auto max-w-3xl px-4 pb-16 pt-32 sm:px-6">
      <Link href="/catalogs/" className="text-sm text-tertiary transition-colors hover:text-primary">
        ← catalogs
      </Link>
      <h1 className="mt-8 text-3xl font-semibold text-primary">{catalog.title.toLowerCase()}</h1>
      <p className="mt-3 max-w-2xl text-secondary">{catalog.summary}</p>
      {catalog.note && <p className="mt-3 max-w-2xl text-sm leading-6 text-tertiary">{catalog.note}</p>}

      <div className="mt-10 grid gap-5 sm:grid-cols-2">
        {catalog.entries.map((entry) => (
          <article key={entry.name} className="rounded-lg border border-border p-5">
            {entry.image && (
              <Image
                src={entry.image.src}
                alt={entry.image.alt}
                width={entry.image.width}
                height={entry.image.height}
                className="mb-4 h-auto max-h-96 w-full rounded-md border border-border object-contain"
              />
            )}
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-lg font-semibold text-primary">{entry.name}</h2>
              {entry.kind && <span className="text-xs text-tertiary">{entry.kind}</span>}
            </div>
            {entry.label && (
              <p className="mt-2 inline-block rounded bg-red-700 px-2 py-0.5 text-xs font-medium text-white">
                {entry.label}
              </p>
            )}
            <p className="mt-2 text-sm leading-6 text-secondary">{entry.description}</p>
            {(entry.where || entry.status) && (
              <p className="mt-2 text-xs text-tertiary">
                {[entry.where, entry.status].filter(Boolean).join(' · ')}
              </p>
            )}
            {entry.links && entry.links.length > 0 && (
              <div className="mt-3 flex flex-wrap gap-3 text-sm">
                {entry.links.map((link) => (
                  <a key={link.href} href={link.href} className="text-primary underline underline-offset-4">
                    {link.label}
                  </a>
                ))}
              </div>
            )}
          </article>
        ))}
      </div>
    </div>
  );
}
