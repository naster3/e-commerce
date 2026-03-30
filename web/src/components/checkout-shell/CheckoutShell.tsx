import type { ReactNode } from 'react';

type CheckoutShellProps = {
  description: string;
  emptyAction: ReactNode;
  emptyDescription: string;
  emptyEyebrow?: string;
  emptyTitle: string;
  eyebrow: string;
  form: ReactNode;
  secondaryAction?: ReactNode;
  summary: ReactNode;
  title: string;
  totalDescription: string;
  totalLabel: string;
  totalValue: string;
  isEmpty?: boolean;
  shellClassName?: string;
};

const CheckoutShell = ({
  description,
  emptyAction,
  emptyDescription,
  emptyEyebrow,
  emptyTitle,
  eyebrow,
  form,
  isEmpty = false,
  secondaryAction,
  shellClassName,
  summary,
  title,
  totalDescription,
  totalLabel,
  totalValue,
}: CheckoutShellProps) => {
  if (isEmpty) {
    return (
      <div className="container-shell py-10">
        <section className="hero-panel p-8 text-center md:p-10">
          {emptyEyebrow ? <p className="eyebrow">{emptyEyebrow}</p> : null}
          <h1 className="mt-3 font-serif text-4xl text-ink md:text-5xl">{emptyTitle}</h1>
          <p className="mt-4 text-slate-600">{emptyDescription}</p>
          <div className="mt-5">{emptyAction}</div>
        </section>
      </div>
    );
  }

  return (
    <div
      className={`container-shell space-y-8 py-8 md:space-y-10 md:py-10 ${shellClassName ?? ''}`.trim()}
    >
      <section className="hero-panel p-6 md:p-8">
        <div className="grid gap-8 lg:grid-cols-[1.1fr_0.9fr] lg:items-end">
          <div className="space-y-5">
            <div className="space-y-4">
              <p className="eyebrow">{eyebrow}</p>
              <div className="space-y-3">
                <h1 className="font-serif text-4xl text-ink md:text-5xl">{title}</h1>
                <p className="max-w-2xl text-base leading-7 text-slate-600">{description}</p>
              </div>
            </div>
            {secondaryAction}
          </div>

          <div className="rounded-[1.75rem] border border-[#e5ddd2] bg-[#171717] p-6 text-white">
            <p className="eyebrow text-white/55">{totalLabel}</p>
            <p className="mt-4 text-4xl font-semibold">{totalValue}</p>
            <p className="mt-2 text-sm text-white/70">{totalDescription}</p>
          </div>
        </div>
      </section>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        {form}
        {summary}
      </div>
    </div>
  );
};

export default CheckoutShell;
