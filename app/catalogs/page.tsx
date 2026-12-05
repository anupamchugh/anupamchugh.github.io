import { Metadata } from 'next';
import Link from 'next/link';
import { catalogs } from '@/lib/catalogs';

export const metadata: Metadata = {
  title: 'catalogs',
  description: 'catalogs of the command-line tools, agents, on-device intelligence, mockups and demo videos behind Anupam Chugh’s apps.',
};

export default function CatalogsPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 pb-16 pt-32 sm:px-6">
      <h1 className="text-3xl font-semibold text-primary">catalogs</h1>
      <p className="mt-3 max-w-2xl text-secondary">
        the parts behind the apps: the command-line tools i build and work with, the agents and mcp servers,
        the on-device intelligence in each app, and the mockups and demo recordings. each entry says where it lives.
      </p>

      <div className="mt-10 grid gap-5 sm:grid-cols-2">
        {catalogs.map((catalog) => (
          <Link
            key={catalog.slug}
            href={`/catalogs/${catalog.slug}/`}
            className="group rounded-lg border border-border p-5 transition-colors hover:border-secondary"
          >
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-lg font-semibold text-primary group-hover:underline underline-offset-4">
                {catalog.title.toLowerCase()}
              </h2>
              <span className="text-xs text-tertiary">{catalog.entries.length} entries</span>
            </div>
            <p className="mt-2 text-sm leading-6 text-secondary">{catalog.summary}</p>
          </Link>
        ))}
      </div>
    </div>
  );
}
