import React from "react";

const TAG_ICONS = {
  circle: "◐", theme: "✦", provocation: "❋", literacy: "☰",
  snack: "◈", outdoor: "▲", numeracy: "◇", creative: "❖",
  stem: "◉", showtell: "◎", hindi: "☰",
};

export const DayCard = ({ day, editable = false, onEdit }) => (
  <div
    data-testid={`day-card-${day.day_number}`}
    className="bg-white rounded-2xl border border-atelier-border shadow-soft overflow-hidden flex flex-col transition-transform hover:-translate-y-0.5"
  >
    <div className="px-5 py-3 border-b border-atelier-border flex items-center justify-between bg-atelier-paper">
      <div>
        <div className="text-[10px] tracking-[0.35em] text-atelier-muted uppercase">Day {day.day_number}</div>
        <div className="font-serif text-lg text-atelier-ink">{day.day_name}</div>
      </div>
      <div className="flex items-center gap-2">
        {day.letter_of_day && (
          <div
            data-testid={`letter-of-day-${day.day_number}`}
            className="text-right leading-tight"
            title={day.letter_stage}
          >
            <div className="text-[9px] tracking-[0.3em] text-atelier-muted uppercase">Letter</div>
            <div className="font-serif text-atelier-red text-lg leading-none">{day.letter_of_day}</div>
          </div>
        )}
        <div className="w-8 h-8 rounded-full bg-atelier-red/10 text-atelier-red flex items-center justify-center font-serif text-sm">
          {day.day_name.charAt(0)}
        </div>
      </div>
    </div>
    <div className="flex-1 divide-y divide-atelier-border">
      {day.blocks.map((b, i) => (
        <div key={i} data-testid={`block-${day.day_number}-${i}`} className={`px-5 py-3 tag-${b.tag}`}>
          <div className="flex items-baseline justify-between gap-3 mb-1">
            <div className="text-[11px] font-medium text-atelier-red tracking-wide">
              <span className="mr-1">{TAG_ICONS[b.tag] || "•"}</span>{b.title}
            </div>
            <div className="text-[10px] font-mono text-atelier-muted whitespace-nowrap">{b.start}–{b.end}</div>
          </div>
          {editable ? (
            <textarea
              data-testid={`block-edit-${day.day_number}-${i}`}
              value={b.instructions}
              onChange={(e) => onEdit && onEdit(i, e.target.value)}
              rows={5}
              className="mt-1 w-full text-[13px] text-atelier-ink bg-white/60 border border-atelier-border/60 rounded-lg p-2 focus:outline-none focus:border-atelier-red resize-y font-sans"
            />
          ) : (
            <div className="text-[13px] text-atelier-ink leading-relaxed whitespace-pre-wrap">
              {b.instructions}
            </div>
          )}
        </div>
      ))}
    </div>
  </div>
);

export default DayCard;
