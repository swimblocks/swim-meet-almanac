// Line drawings for the not-found and error pages. They draw in the text colour, so they
// follow the light and dark themes, and they are decoration: the headings say the same.

// An empty lane: lane ropes on either side, a starting block and still water, nobody in it.
export function EmptyLane() {
  return (
    <svg className="drawing" viewBox="0 0 320 140" aria-hidden="true" focusable="false">
      <g fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
        {/* deck and the starting block */}
        <path d="M12 118h296" />
        <path d="M26 118v-28h26l6 10v18" />
        <path d="M30 90l-4-10h20" />
        {/* lane ropes, in perspective */}
        <path d="M62 112L300 40" />
        <path d="M62 132L308 70" strokeDasharray="2 7" />
        <path d="M62 92L292 22" strokeDasharray="2 7" />
        {/* the empty lane's still water */}
        <path d="M120 104q8 -4 16 0t16 0" opacity=".6" />
        <path d="M190 82q8 -4 16 0t16 0" opacity=".6" />
        <path d="M250 64q6 -3 12 0t12 0" opacity=".6" />
        {/* a lone pull buoy floating where the swimmer should be */}
        <ellipse cx="168" cy="92" rx="11" ry="6" />
        <path d="M160 88q8 6 16 0" />
      </g>
    </svg>
  );
}

// A false start: the recall rope dropping across the pool, swimmers popping up under it.
export function RecallRope() {
  return (
    <svg className="drawing" viewBox="0 0 320 140" aria-hidden="true" focusable="false">
      <g fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        {/* the poles */}
        <path d="M20 124V22M300 124V22" />
        {/* the rope, dropping: one end still up, the rest sagging to the water */}
        <path d="M20 26q60 10 110 52t170 -52" />
        <g strokeWidth="3">
          <path d="M60 40v4M95 58v4M130 76v4M165 80v4M200 70v4M235 54v4M270 36v4" />
        </g>
        {/* motion lines */}
        <path d="M120 60l-6 -8M150 66l0 -10M180 62l6 -8" opacity=".6" />
        {/* water */}
        <path d="M30 112q10 -5 20 0t20 0t20 0t20 0t20 0t20 0t20 0t20 0t20 0t20 0t20 0t20 0t20 0" />
        {/* swimmers' heads, looking up */}
        <circle cx="90" cy="104" r="7" />
        <circle cx="160" cy="104" r="7" />
        <circle cx="230" cy="104" r="7" />
        <path d="M86 102h1M93 102h1M156 102h1M163 102h1M226 102h1M233 102h1" strokeWidth="2.5" />
        {/* an arm up, mid-stroke */}
        <path d="M168 100l12 -16" />
      </g>
    </svg>
  );
}
