import { onScroll, type ScrollObserver } from 'animejs';
import { useEffect, useRef, useState } from 'react';

export function useHeroMetricsProgress() {
  const [metricsScrollProgress, setMetricsScrollProgress] = useState(0);
  const heroScrollRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const heroNode = heroScrollRef.current;
    if (!heroNode) return;

    const updateMetricsProgress = (scrollY: number) => {
      const heroTop = heroNode.offsetTop;
      const localScroll = Math.max(0, scrollY - heroTop + 24);
      const progress = Math.min(1, Math.max(0, localScroll / 140));
      setMetricsScrollProgress(progress);
    };

    updateMetricsProgress(window.scrollY);

    const observer: ScrollObserver = onScroll({
      target: heroNode,
      onUpdate: (self) => {
        updateMetricsProgress(self.scroll);
      },
      onResize: () => {
        updateMetricsProgress(window.scrollY);
      },
    });

    return () => {
      observer.revert();
    };
  }, []);

  return {
    heroScrollRef,
    metricsScrollProgress,
  };
}

export default useHeroMetricsProgress;
