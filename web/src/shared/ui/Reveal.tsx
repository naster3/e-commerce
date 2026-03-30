import { animate, type JSAnimation } from 'animejs';
import { type CSSProperties, type HTMLAttributes, type ReactNode, useEffect, useRef, useState } from 'react';

type RevealTag = 'div' | 'section' | 'article' | 'header' | 'footer';
type RevealVariant = 'rise' | 'fade' | 'scale';

type RevealProps = HTMLAttributes<HTMLElement> & {
  as?: RevealTag;
  children: ReactNode;
  delay?: number;
  once?: boolean;
  threshold?: number;
  variant?: RevealVariant;
};

const getHiddenTransform = (variant: RevealVariant) => {
  switch (variant) {
    case 'fade':
      return 'translate3d(0, 0, 0) scale(1)';
    case 'scale':
      return 'translate3d(0, 18px, 0) scale(0.97)';
    case 'rise':
    default:
      return 'translate3d(0, 28px, 0) scale(1)';
  }
};

const getHiddenY = (variant: RevealVariant) => {
  switch (variant) {
    case 'fade':
      return 0;
    case 'scale':
      return 18;
    case 'rise':
    default:
      return 28;
  }
};

const getHiddenScale = (variant: RevealVariant) => {
  return variant === 'scale' ? 0.97 : 1;
};

const Reveal = ({
  as = 'div',
  children,
  className,
  delay = 0,
  once = true,
  threshold = 0.18,
  variant = 'rise',
  style,
  ...rest
}: RevealProps) => {
  const ref = useRef<HTMLElement | null>(null);
  const [visible, setVisible] = useState(false);
  const reducedMotionRef = useRef(false);
  const animationRef = useRef<JSAnimation | null>(null);
  const Component = as;

  useEffect(() => {
    const node = ref.current;
    if (!node) return;

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    reducedMotionRef.current = reducedMotion;
    if (reducedMotion) {
      node.style.opacity = '1';
      node.style.transform = 'translate3d(0, 0, 0) scale(1)';
      node.style.filter = 'blur(0px)';
      setVisible(true);
      return;
    }

    node.style.opacity = '0';
    node.style.transform = getHiddenTransform(variant);
    node.style.filter = 'blur(10px)';

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setVisible(true);
          if (once) observer.disconnect();
        } else if (!once) {
          setVisible(false);
        }
      },
      {
        threshold,
        rootMargin: '0px 0px -8% 0px',
      }
    );

    observer.observe(node);
    return () => observer.disconnect();
  }, [once, threshold, variant]);

  useEffect(() => {
    const node = ref.current;
    if (!node || reducedMotionRef.current) return;

    animationRef.current?.cancel();

    if (visible) {
      animationRef.current = animate(node, {
        opacity: 1,
        y: 0,
        scale: 1,
        filter: 'blur(0px)',
        delay,
        duration: 760,
        ease: 'outExpo',
      });
    } else if (!once) {
      animationRef.current = animate(node, {
        opacity: 0,
        y: getHiddenY(variant),
        scale: getHiddenScale(variant),
        filter: 'blur(10px)',
        duration: 420,
        ease: 'outExpo',
      });
    }

    return () => {
      animationRef.current?.cancel();
    };
  }, [delay, once, variant, visible]);

  const classes = ['reveal', `reveal-${variant}`, visible ? 'is-visible' : '', className]
    .filter(Boolean)
    .join(' ');

  const mergedStyle = {
    ...(style || {}),
    ['--reveal-delay' as string]: `${delay}ms`,
  } as CSSProperties;

  return (
    <Component ref={ref as never} className={classes} style={mergedStyle} {...rest}>
      {children}
    </Component>
  );
};

export default Reveal;
