import { useEffect, useMemo, useRef, useState } from 'react';

type AnimatedNumberProps = {
  value: number;
  durationMs?: number;
  delayMs?: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  className?: string;
};

const AnimatedNumber = ({
  value,
  durationMs = 1100,
  delayMs = 0,
  prefix = '',
  suffix = '',
  decimals = 0,
  className,
}: AnimatedNumberProps) => {
  const ref = useRef<HTMLSpanElement | null>(null);
  const [displayValue, setDisplayValue] = useState(0);
  const [hasStarted, setHasStarted] = useState(false);

  useEffect(() => {
    const node = ref.current;
    if (!node) return;

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reducedMotion) {
      setDisplayValue(value);
      setHasStarted(true);
      return;
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setHasStarted(true);
          observer.disconnect();
        }
      },
      {
        threshold: 0.3,
        rootMargin: '0px 0px -10% 0px',
      }
    );

    observer.observe(node);
    return () => observer.disconnect();
  }, [value]);

  useEffect(() => {
    if (!hasStarted) return;

    let frameId = 0;
    let timeoutId: ReturnType<typeof setTimeout> | null = null;
    const startValue = 0;

    const step = (startTime: number) => {
      const tick = (now: number) => {
        const progress = Math.min((now - startTime) / durationMs, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const nextValue = startValue + (value - startValue) * eased;
        setDisplayValue(nextValue);
        if (progress < 1) {
          frameId = window.requestAnimationFrame(tick);
        }
      };

      frameId = window.requestAnimationFrame(tick);
    };

    timeoutId = setTimeout(() => {
      step(performance.now());
    }, delayMs);

    return () => {
      if (timeoutId) clearTimeout(timeoutId);
      if (frameId) cancelAnimationFrame(frameId);
    };
  }, [delayMs, durationMs, hasStarted, value]);

  const formatted = useMemo(() => {
    const rounded = Number(displayValue.toFixed(decimals));
    return `${prefix}${rounded.toLocaleString('es-DO', {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    })}${suffix}`;
  }, [decimals, displayValue, prefix, suffix]);

  return (
    <span ref={ref} className={className}>
      {formatted}
    </span>
  );
};

export default AnimatedNumber;
