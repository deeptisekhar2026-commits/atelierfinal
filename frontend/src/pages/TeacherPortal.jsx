import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "../components/ui/tabs";
import { Button } from "../components/ui/button";
import { toast } from "sonner";
import { LogOut, Sparkles, BookOpen, Music4, Heart, Palette, Ruler } from "lucide-react";
import Logo from "../components/Logo";
import DayCard from "../components/DayCard";
import { getActiveCurriculum } from "../lib/api";

const CLASS_LABEL = {
  pre_nursery: "Pre-Nursery", nursery: "Nursery", k1: "K1", k2: "K2",
};

export default function TeacherPortal() {
  const [cur, setCur] = useState(null);
  const [loading, setLoading] = useState(true);
  const nav = useNavigate();
  const role = localStorage.getItem("atelier_role") || "";

  useEffect(() => {
    if (!localStorage.getItem("atelier_token")) { nav("/"); return; }
    if (role === "admin") { nav("/admin"); return; }
    getActiveCurriculum()
      .then(setCur)
      .catch(() => toast.error("Could not load curriculum."))
      .finally(() => setLoading(false));
  }, [nav, role]);

  const logout = () => { localStorage.clear(); nav("/"); };

  if (loading) return <div className="min-h-screen flex items-center justify-center text-atelier-muted">Loading studio…</div>;
  if (!cur) return null;

  return (
    <div className="min-h-screen paper-texture">
      <header className="sticky top-0 z-30 bg-atelier-cream/95 backdrop-blur border-b border-atelier-border">
        <div className="max-w-7xl mx-auto px-6 py-3 flex items-center justify-between gap-4">
          <Logo size="sm" />
          <div className="flex-1" />
          <div className="hidden md:block text-right">
            <div className="text-[10px] tracking-[0.3em] text-atelier-muted uppercase">Class</div>
            <div className="font-serif text-lg text-atelier-ink">{CLASS_LABEL[role] || role}</div>
          </div>
          <Button data-testid="logout-button" variant="ghost" onClick={logout}
            className="text-atelier-red hover:bg-atelier-paper rounded-full">
            <LogOut className="w-4 h-4 mr-2" strokeWidth={1.5} /> Sign out
          </Button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-10 space-y-8">
        {cur.circular && (
          <div data-testid="circular-banner" className="bg-atelier-red text-white rounded-2xl px-6 py-4 shadow-warm">
            <div className="text-[10px] tracking-[0.35em] uppercase opacity-80 mb-1">Circular</div>
            <div className="text-sm leading-relaxed">{cur.circular}</div>
          </div>
        )}

        {/* Hero */}
        <section className="grid lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-white rounded-2xl border border-atelier-border p-8 shadow-soft">
            <div className="text-[10px] tracking-[0.35em] text-atelier-red uppercase mb-3">
              {cur.month} • {cur.class_label} • {cur.timings_override || cur.hours}
            </div>
            <h1 className="font-serif text-4xl md:text-5xl text-atelier-ink leading-tight">{cur.theme}</h1>
            {cur.value && (
              <div className="mt-2 inline-flex items-center gap-1.5 text-atelier-red text-sm">
                <Heart className="w-3.5 h-3.5" strokeWidth={1.5} /> Value of the month: <span className="font-medium">{cur.value}</span>
              </div>
            )}
            {cur.unit_overview && (
              <p className="mt-5 text-atelier-ink/80 leading-relaxed text-[15px]">
                {cur.unit_overview}
              </p>
            )}
            <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              <StatCell label="Letters" value={cur.letters || "—"} />
              <StatCell label="Numbers" value={cur.numbers || "—"} />
              <StatCell label="Colour" value={cur.color_of_month || "—"} />
              <StatCell label="Shape" value={cur.shape_of_month || "—"} />
            </div>
          </div>

          <div className="space-y-4">
            <SidePanel icon={<Music4 className="w-3.5 h-3.5" strokeWidth={1.5} />} title="Rhymes" items={cur.rhymes} />
            <SidePanel icon={<BookOpen className="w-3.5 h-3.5" strokeWidth={1.5} />} title="Stories" items={cur.stories} />
          </div>
        </section>

        {/* Literacy & Numeracy month plan */}
        {(cur.literacy_skills || cur.numerical_skills) && (
          <section className="grid md:grid-cols-2 gap-4">
            {cur.literacy_skills && (
              <InfoCard icon={<Palette className="w-3.5 h-3.5" strokeWidth={1.5} />} title="Literacy skills — month">
                {cur.literacy_skills}
              </InfoCard>
            )}
            {cur.numerical_skills && (
              <InfoCard icon={<Ruler className="w-3.5 h-3.5" strokeWidth={1.5} />} title="Numerical skills — month">
                {cur.numerical_skills}
              </InfoCard>
            )}
          </section>
        )}

        {/* Weeks */}
        <Tabs defaultValue="1" className="w-full">
          <TabsList data-testid="week-tabs" className="bg-atelier-paper rounded-full p-1 h-11">
            {cur.weeks.map((w) => (
              <TabsTrigger key={w.week_number} value={String(w.week_number)}
                data-testid={`week-${w.week_number}-tab`}
                className="rounded-full data-[state=active]:bg-atelier-red data-[state=active]:text-white px-5 h-9 text-sm">
                Week {w.week_number}
              </TabsTrigger>
            ))}
          </TabsList>
          {cur.weeks.map((w) => (
            <TabsContent key={w.week_number} value={String(w.week_number)} className="mt-6">
              {w.week_focus && (
                <div className="mb-4 bg-atelier-paper border-l-4 border-atelier-red rounded-xl px-5 py-3 text-sm">
                  <span className="font-serif text-atelier-red mr-2">Week {w.week_number} focus —</span>
                  <span className="text-atelier-ink">{w.week_focus}</span>
                </div>
              )}
              <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-5 gap-4">
                {w.days.map((d) => <DayCard key={d.day_number} day={d} />)}
              </div>
            </TabsContent>
          ))}
        </Tabs>

        <footer className="pt-8 pb-6 text-center text-[11px] text-atelier-muted tracking-wide">
          <Sparkles className="inline w-3.5 h-3.5 mr-1 text-atelier-red" strokeWidth={1.5} />
          Atelier International — Reggio-Inspired Curriculum
        </footer>
      </main>
    </div>
  );
}

const StatCell = ({ label, value }) => (
  <div>
    <div className="text-[10px] tracking-[0.3em] text-atelier-muted uppercase">{label}</div>
    <div className="font-medium mt-0.5">{value}</div>
  </div>
);

const SidePanel = ({ icon, title, items }) => (
  <div className="bg-atelier-paper rounded-2xl p-5 border border-atelier-border">
    <div className="flex items-center gap-2 text-atelier-red text-[10px] tracking-[0.35em] uppercase mb-2">
      {icon} {title}
    </div>
    <ul className="text-sm text-atelier-ink space-y-1">
      {items && items.length > 0
        ? items.map((r, i) => <li key={i}>• {r}</li>)
        : <li className="text-atelier-muted">—</li>}
    </ul>
  </div>
);

const InfoCard = ({ icon, title, children }) => (
  <div className="bg-white rounded-2xl border border-atelier-border p-5 shadow-soft">
    <div className="flex items-center gap-2 text-atelier-red text-[10px] tracking-[0.35em] uppercase mb-2">
      {icon} {title}
    </div>
    <div className="text-sm text-atelier-ink leading-relaxed whitespace-pre-wrap">{children}</div>
  </div>
);
