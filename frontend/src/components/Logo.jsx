import React from "react";

export const Logo = ({ size = "md" }) => {
  const map = {
    sm: { main: "text-2xl", sub: "text-[9px] tracking-[0.35em]" },
    md: { main: "text-4xl md:text-5xl", sub: "text-[11px] md:text-xs tracking-[0.4em]" },
    lg: { main: "text-6xl md:text-7xl", sub: "text-xs md:text-sm tracking-[0.45em]" },
  };
  const s = map[size] || map.md;
  return (
    <div data-testid="atelier-logo" className="text-center leading-none select-none">
      <div className={`${s.main} font-serif font-semibold text-atelier-red tracking-[0.06em]`}>
        ATELIER
      </div>
      <div className="mt-1 font-serif text-atelier-ink tracking-[0.35em] text-[10px] md:text-xs">
        INTERNATIONAL
      </div>
      <div className={`mt-1 font-serif text-atelier-ink ${s.sub}`}>
        PRE-SCHOOL <span className="mx-2">■</span> CHILD CARE
      </div>
    </div>
  );
};

export default Logo;
