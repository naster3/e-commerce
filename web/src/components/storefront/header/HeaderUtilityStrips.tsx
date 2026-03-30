import { PROMO_UTILITY_MESSAGES, TOP_UTILITY_MESSAGES } from './header.config';

const HeaderUtilityStrips = () => {
  return (
    <>
      <div className="border-b border-[#24211d] bg-[#171717] text-white">
        <div className="top-utility-strip container-shell flex flex-wrap items-center justify-between gap-3 py-2 text-xs uppercase tracking-[0.18em]">
          <p>{TOP_UTILITY_MESSAGES[0]}</p>
          <div className="hidden items-center gap-4 md:flex">
            <span>{TOP_UTILITY_MESSAGES[1]}</span>
            <span>{TOP_UTILITY_MESSAGES[2]}</span>
          </div>
        </div>
      </div>

      <div className="promo-utility-strip mt-4 hidden grid-cols-3 items-center rounded-full px-5 py-3 text-xs uppercase tracking-[0.18em] md:grid">
        <span className="truncate text-left">{PROMO_UTILITY_MESSAGES[0]}</span>
        <span className="truncate text-center">{PROMO_UTILITY_MESSAGES[1]}</span>
        <span className="truncate text-right">{PROMO_UTILITY_MESSAGES[2]}</span>
      </div>
    </>
  );
};

export default HeaderUtilityStrips;
