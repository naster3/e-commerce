import { animate } from 'animejs';
import { useEffect, useRef } from 'react';
import AnimatedNumber from '../../../shared/ui/AnimatedNumber';
import Reveal from '../../../shared/ui/Reveal';
import { HERO_STATS } from './hero.config';

type HeroMetricsPanelProps = {
  progress: number;
};

const HeroMetricsPanel = ({ progress }: HeroMetricsPanelProps) => {
  const heroMetricsGlowRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const glowNode = heroMetricsGlowRef.current;
    if (!glowNode || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      return;
    }

    const animation = animate(glowNode, {
      keyframes: [
        { opacity: 0.5, scale: 0.92, x: 0, y: 0 },
        { opacity: 0.9, scale: 1.08, x: 10, y: 8 },
        { opacity: 0.58, scale: 0.95, x: 4, y: 3 },
        { opacity: 0.5, scale: 0.92, x: 0, y: 0 },
      ],
      duration: 7500,
      ease: 'inOutSine',
      loop: true,
    });

    return () => {
      animation.cancel();
    };
  }, []);

  const metricsLift = (1 - progress) * 88;
  const metricsOpacity = 0.34 + progress * 0.66;
  const metricsBlur = (1 - progress) * 3.1;
  const metricsScale = 0.9 + progress * 0.1;

  return (
    <Reveal
      as="div"
      variant="fade"
      delay={120}
      className="hero-metrics-panel hero-metrics-follow xl:mt-16 xl:self-start"
      style={{
        transform: `translate3d(0, ${-metricsLift}px, 0) scale(${metricsScale})`,
        opacity: metricsOpacity,
        filter: `blur(${metricsBlur}px)`,
      }}
    >
      <div ref={heroMetricsGlowRef} className="hero-metrics-glow-orb" aria-hidden="true" />
      <p className="eyebrow">NOVA en numeros</p>
      <div className="mt-4 space-y-3">
        {HERO_STATS.map((stat, index) => (
          <Reveal
            key={stat.label}
            as="div"
            variant="fade"
            delay={180 + index * 90}
            className="hero-metric-row"
          >
            <div>
              <div className="metric-card__value">
                <AnimatedNumber value={stat.value} delayMs={240 + index * 120} />
                <span className="metric-card__suffix">{stat.suffix.trim()}</span>
              </div>
              <p className="metric-card__label">{stat.label}</p>
            </div>
            <p className="hero-metric-note">{stat.note}</p>
          </Reveal>
        ))}
      </div>
    </Reveal>
  );
};

export default HeroMetricsPanel;

