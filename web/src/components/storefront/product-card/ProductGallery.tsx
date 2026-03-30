import { animate, type JSAnimation } from 'animejs';
import { useEffect, useRef } from 'react';
import Reveal from '../../../shared/ui/Reveal';
import useAnimeFloat from '../../../shared/motion/useAnimeFloat';

type ProductGalleryProps = {
  productName?: string;
  activeImage: string;
  images: string[];
  onSelectImage: (image: string) => void;
};

const ProductGallery = ({
  productName,
  activeImage,
  images,
  onSelectImage,
}: ProductGalleryProps) => {
  const productImageFrameRef = useRef<HTMLDivElement | null>(null);
  const productImageRef = useRef<HTMLImageElement | null>(null);
  const galleryAnimationRef = useRef<JSAnimation | null>(null);

  useAnimeFloat(productImageFrameRef, {
    duration: 11500,
    lift: -8,
    baseScale: 1.01,
    peakScale: 1.045,
  });

  useEffect(() => {
    const imageNode = productImageRef.current;
    if (!imageNode || !activeImage) return;

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      imageNode.style.opacity = '1';
      imageNode.style.transform = 'translate3d(0, 0, 0) scale(1)';
      return;
    }

    galleryAnimationRef.current?.cancel();
    imageNode.style.opacity = '0.2';
    imageNode.style.transform = 'translate3d(0, 10px, 0) scale(1.05)';

    galleryAnimationRef.current = animate(imageNode, {
      opacity: [0.2, 1],
      y: [10, 0],
      scale: [1.05, 1],
      duration: 520,
      ease: 'outExpo',
    });

    return () => {
      galleryAnimationRef.current?.cancel();
    };
  }, [activeImage]);

  return (
    <Reveal as="div" variant="fade" className="space-y-4">
      <div
        ref={productImageFrameRef}
        className="overflow-hidden rounded-[2rem] border border-[#e5ddd2] bg-[#ece2d5]"
      >
        <img
          ref={productImageRef}
          src={activeImage || '/placeholder.svg'}
          alt={productName}
          className="h-[620px] w-full object-cover"
        />
      </div>
      <div className="grid grid-cols-4 gap-3">
        {[activeImage, ...images.filter((image) => image !== activeImage)].slice(0, 4).map((image) => (
          <button
            key={image}
            type="button"
            onClick={() => onSelectImage(image)}
            className={`thumb-button overflow-hidden rounded-[1.25rem] border ${activeImage === image ? 'product-thumb-active border-[#171717]' : 'border-[#e5ddd2]'
              } bg-[#f5ede4]`}
          >
            <img src={image} alt="Miniatura" className="h-28 w-full object-cover" />
          </button>
        ))}
      </div>
    </Reveal>
  );
};

export default ProductGallery;

