import catalogRecords from "../content/catalogs.json";

export type CatalogLink = { href: string; label: string };

export type CatalogImage = { src: string; alt: string; width: number; height: number };

export type CatalogEntry = {
  name: string;
  description: string;
  /** The app or repository the entry lives in. */
  where?: string;
  /** Framework, kind or role, shown small beside the name. */
  kind?: string;
  /** Plain-words state such as "shipped", "in review" or "in progress". */
  status?: string;
  /** A short honesty label shown on the entry, e.g. "Recorded session, not live". */
  label?: string;
  image?: CatalogImage;
  links?: CatalogLink[];
};

export type Catalog = {
  slug: string;
  title: string;
  summary: string;
  /** Rules the page keeps, shown under the summary. */
  note?: string;
  entries: CatalogEntry[];
};

export const catalogs: Catalog[] = catalogRecords.catalogs;

export function getCatalog(slug: string): Catalog | undefined {
  return catalogs.find((catalog) => catalog.slug === slug);
}
