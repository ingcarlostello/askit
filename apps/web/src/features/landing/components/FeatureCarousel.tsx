"use client";

import { ArrowLeft, ArrowRight } from "lucide-react";
import { useEffect, useRef, useState, type ReactNode } from "react";
import { cx } from "@/lib/cx";
import { APP_SCREEN } from "../landing.constants";

type Slide = { title: string; text: string; alt: string; screen: ReactNode };

type FeatureCarouselProps = {
  slides: Slide[];
  previousLabel: string;
  nextLabel: string;
};

// Scale that fits the 1280px-wide app screen in the laptop on desktop,
// used until the real width is measured.
const DEFAULT_SCALE = 0.684;

export function FeatureCarousel({ slides, previousLabel, nextLabel }: FeatureCarouselProps) {
  const [index, setIndex] = useState(0);
  const [scale, setScale] = useState(DEFAULT_SCALE);
  const boxRef = useRef<HTMLDivElement>(null);
  const slide = slides[index];

  // The scale depends on the laptop's rendered width, which only the browser knows.
  useEffect(() => {
    const box = boxRef.current;
    if (!box) return;
    const observer = new ResizeObserver(([entry]) => setScale(entry.contentRect.width / APP_SCREEN.width));
    observer.observe(box);
    return () => observer.disconnect();
  }, []);

  function go(step: number) {
    setIndex((current) => (current + step + slides.length) % slides.length);
  }

  return (
    <>
      <div className="relative w-full overflow-hidden rounded-xl bg-control px-3 pt-6 sm:px-6 sm:pt-12">
        <div aria-hidden className="pointer-events-none absolute -bottom-50 left-1/2 h-125 w-225 -translate-x-1/2 glow-lime" />
        <div className="relative mx-auto max-w-225">
          <div className="rounded-t-xl rounded-b-sm bg-device px-3 pt-3 pb-4 shadow-device">
            <div
              ref={boxRef}
              role="img"
              aria-label={slide.alt}
              className="relative aspect-[16/10] w-full overflow-hidden rounded-md bg-canvas"
            >
              <div
                key={index}
                style={{ width: APP_SCREEN.width, height: APP_SCREEN.height, transform: `scale(${scale})` }}
                className="absolute top-0 left-0 origin-top-left motion-safe:animate-fade"
              >
                {slide.screen}
              </div>
            </div>
          </div>
          <div aria-hidden className="relative -mx-[6%] h-4 rounded-b-lg bg-device-base">
            <span className="absolute top-0 left-1/2 h-1.5 w-30 -translate-x-1/2 rounded-b-lg bg-device-notch" />
          </div>
        </div>
        <div className="h-12" />
      </div>

      <div className="flex w-full items-center justify-between gap-4">
        <button
          type="button"
          onClick={() => go(-1)}
          aria-label={previousLabel}
          className="grid size-12 shrink-0 cursor-pointer place-items-center rounded-full border border-dash transition-colors duration-120 hover:bg-control"
        >
          <ArrowLeft size={18} aria-hidden />
        </button>
        <div aria-live="polite" className="flex min-w-0 flex-1 flex-col items-center gap-2 text-center">
          <h3 key={`title-${index}`} className="text-card-title motion-safe:animate-fade">
            {slide.title}
          </h3>
          <p key={`text-${index}`} className="max-w-110 text-body-sm text-fg-muted motion-safe:animate-fade">
            {slide.text}
          </p>
          <div aria-hidden className="mt-1 flex gap-1.5">
            {slides.map((s, i) => (
              <span
                key={s.title}
                className={cx(
                  "h-1.5 rounded-full transition-all duration-300 ease-out",
                  i === index ? "w-5.5 bg-fg" : "w-1.5 bg-dot-off",
                )}
              />
            ))}
          </div>
        </div>
        <button
          type="button"
          onClick={() => go(1)}
          aria-label={nextLabel}
          className="grid size-12 shrink-0 cursor-pointer place-items-center rounded-full bg-ink text-on-inverse transition-colors duration-120 hover:bg-ink/85"
        >
          <ArrowRight size={18} aria-hidden />
        </button>
      </div>
    </>
  );
}
