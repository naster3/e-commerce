import { Link } from 'react-router-dom';
import Reveal from '../shared/ui/Reveal';

type SectionHeadingProps = {
  eyebrow: string;
  title: string;
  description?: string;
  ctaLabel?: string;
  ctaHref?: string;
};

const SectionHeading = ({
  eyebrow,
  title,
  description,
  ctaLabel,
  ctaHref,
}: SectionHeadingProps) => (
  <Reveal as="div" variant="rise" className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
    <div className="max-w-2xl space-y-3">
      <p className="eyebrow">{eyebrow}</p>
      <h2 className="font-serif text-3xl leading-none text-ink md:text-5xl">{title}</h2>
      {description ? <p className="max-w-xl text-base text-slate-600">{description}</p> : null}
    </div>
    {ctaLabel && ctaHref ? (
      <Link
        to={ctaHref}
        className="inline-flex items-center gap-2 text-sm font-semibold uppercase tracking-[0.18em] text-[#3f3a35] transition hover:text-black"
      >
        {ctaLabel}
        <span aria-hidden="true">-&gt;</span>
      </Link>
    ) : null}
  </Reveal>
);

export default SectionHeading;
