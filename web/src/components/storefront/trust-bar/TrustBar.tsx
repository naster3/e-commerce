import Reveal from '../../../shared/ui/Reveal';
import type { TrustItem } from './types';

type TrustBarProps = {
  items: TrustItem[];
};

const TrustBar = ({ items }: TrustBarProps) => (
  <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
    {items.map((item, index) => {
      const Icon = item.icon;
      return (
        <Reveal key={item.title} as="article" variant="scale" delay={index * 90} className="trust-card card-spotlight">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#171717] text-white">
            <Icon className="h-5 w-5" />
          </div>
          <h3 className="mt-4 text-base font-semibold text-ink">{item.title}</h3>
          <p className="mt-2 text-sm text-slate-600">{item.description}</p>
        </Reveal>
      );
    })}
  </section>
);

export default TrustBar;

