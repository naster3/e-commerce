import { useHeroMetricsProgress } from '../../../app/hooks';
import Reveal from '../../../shared/ui/Reveal';
import HeroContent from './HeroContent';
import HeroMedia from './HeroMedia';
import HeroMetricsPanel from './HeroMetricsPanel';
import type { HeroSectionProps } from './types';

const HeroSection = ({ heroPrimary, heroSecondary }: HeroSectionProps) => {
  const { heroScrollRef, metricsScrollProgress } = useHeroMetricsProgress();

  return (
    <div ref={heroScrollRef}>
      <Reveal
        as="section"
        variant="fade"
        className="grid gap-7 xl:grid-cols-[1.48fr_0.52fr] 2xl:gap-10"
      >
        <div className="hero-panel home-hero-panel hero-glow overflow-hidden p-6 md:p-10">
          <div className="grid gap-8 2xl:grid-cols-[0.82fr_1.18fr] 2xl:items-center">
            <HeroContent />
            <HeroMedia heroPrimary={heroPrimary} heroSecondary={heroSecondary} />
          </div>
        </div>
        <HeroMetricsPanel progress={metricsScrollProgress} />
      </Reveal>
    </div>
  );
};

export default HeroSection;

