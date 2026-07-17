import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Textarea } from "../components/ui/textarea";
import { Label } from "../components/ui/label";
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter,
} from "../components/ui/dialog";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "../components/ui/select";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "../components/ui/tabs";
import {
  LogOut, Download, KeyRound, Palette as PaletteIcon, Megaphone, Clock, RefreshCw, Save, Edit3,
} from "lucide-react";
import Logo from "../components/Logo";
import DayCard from "../components/DayCard";
import {
  getConfig, setActiveMonth, setTheme, setTimings, setCircular,
  changePassword, getCurriculum, updateCurriculum, excelDownloadUrl, regenerate,
} from "../lib/api";

export default function AdminPanel() {
  const nav = useNavigate();
  const [config, setConfig] = useState(null);
  const [selectedClass, setSelectedClass] = useState("pre_nursery");
  const [selectedMonth, setSelectedMonth] = useState("January");
  const [curriculum, setCurriculumState] = useState(null);
  const [editing, setEditing] = useState(false);
  const [circularText, setCircularText] = useState("");

  useEffect(() => {
    if (localStorage.getItem("atelier_role") !== "admin") { nav("/"); return; }
    load();
  }, []); // eslint-disable-line

  const load = async () => {
    try {
      const c = await getConfig();
      setConfig(c);
      setCircularText(c.circular || "");
    } catch (e) { toast.error("Failed to load config"); }
  };

  const loadCurriculum = async (cls, mo) => {
    try {
      const doc = await getCurriculum(cls, mo);
      setCurriculumState(doc);
    } catch { toast.error("Failed to load curriculum"); }
  };

  useEffect(() => {
    if (selectedClass && selectedMonth) loadCurriculum(selectedClass, selectedMonth);
  }, [selectedClass, selectedMonth]);

  const logout = () => { localStorage.clear(); nav("/"); };

  const applyActiveMonth = async (class_id, month) => {
    await setActiveMonth(class_id, month);
    toast.success(`${class_id.replace("_", " ")} → ${month} is now live for teachers`);
    load();
  };

  const doDownload = async () => {
    const { url, token } = excelDownloadUrl(selectedClass, selectedMonth);
    const res = await fetch(url, { headers: { Authorization: `Bearer ${token}` } });
    if (!res.ok) return toast.error("Download failed");
    const blob = await res.blob();
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `Atelier_${selectedClass}_${selectedMonth}.xlsx`;
    a.click();
    URL.revokeObjectURL(a.href);
    toast.success("Excel downloaded");
  };

  const saveEdits = async () => {
    await updateCurriculum(selectedClass, selectedMonth, curriculum);
    setEditing(false);
    toast.success("Curriculum saved");
  };

  const regen = async () => {
    if (!window.confirm("Discard edits and rebuild from seed template?")) return;
    await regenerate(selectedClass, selectedMonth);
    await loadCurriculum(selectedClass, selectedMonth);
    toast.success("Regenerated from template");
  };

  const editBlock = (weekIdx, dayIdx, blockIdx, newText) => {
    setCurriculumState((prev) => {
      const cp = { ...prev, weeks: prev.weeks.map((w) => ({ ...w, days: w.days.map((d) => ({ ...d, blocks: d.blocks.map((b) => ({ ...b })) })) })) };
      cp.weeks[weekIdx].days[dayIdx].blocks[blockIdx].instructions = newText;
      return cp;
    });
  };

  if (!config) return <div className="min-h-screen flex items-center justify-center text-atelier-muted">Loading…</div>;

  return (
    <div className="min-h-screen paper-texture">
      <header className="sticky top-0 z-30 bg-atelier-cream/95 backdrop-blur border-b border-atelier-border">
        <div className="max-w-7xl mx-auto px-6 py-3 flex items-center gap-4">
          <Logo size="sm" />
          <div className="hidden md:block ml-4 text-[10px] tracking-[0.35em] uppercase text-atelier-red border border-atelier-red rounded-full px-3 py-1">
            Admin Panel
          </div>
          <div className="flex-1" />
          <Button data-testid="logout-button" variant="ghost" onClick={logout} className="text-atelier-red hover:bg-atelier-paper rounded-full">
            <LogOut className="w-4 h-4 mr-2" strokeWidth={1.5} /> Sign out
          </Button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8 space-y-8">
        {/* Bento grid — Active month selectors per class */}
        <section className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
          {config.classes.map((c) => (
            <ActiveMonthCard
              key={c.id}
              cls={c}
              months={config.months}
              current={config.active_months[c.id]}
              onChange={(m) => applyActiveMonth(c.id, m)}
            />
          ))}
        </section>

        {/* Editor Section */}
        <section className="bg-white rounded-2xl border border-atelier-border p-6 shadow-soft">
          <div className="flex flex-wrap items-end gap-4 mb-6">
            <div>
              <Label className="text-[10px] tracking-[0.3em] uppercase text-atelier-muted">Class</Label>
              <Select value={selectedClass} onValueChange={setSelectedClass}>
                <SelectTrigger data-testid="edit-class-select" className="w-40 mt-1 rounded-xl border-atelier-border">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {config.classes.map((c) => <SelectItem key={c.id} value={c.id}>{c.label}</SelectItem>)}
                </SelectContent>
              </Select>
            </div>
            <div>
              <Label className="text-[10px] tracking-[0.3em] uppercase text-atelier-muted">Month</Label>
              <Select value={selectedMonth} onValueChange={setSelectedMonth}>
                <SelectTrigger data-testid="edit-month-select" className="w-40 mt-1 rounded-xl border-atelier-border">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {config.months.map((m) => <SelectItem key={m} value={m}>{m}</SelectItem>)}
                </SelectContent>
              </Select>
            </div>
            <div className="flex-1" />
            <Button data-testid="download-excel-button" onClick={doDownload}
              className="rounded-full bg-atelier-red hover:bg-atelier-red-dark text-white active:scale-95 transition-colors">
              <Download className="w-4 h-4 mr-2" strokeWidth={1.5} /> Download Excel
            </Button>
            {editing ? (
              <>
                <Button data-testid="save-curriculum-button" onClick={saveEdits}
                  className="rounded-full bg-atelier-sage hover:opacity-90 text-white active:scale-95 transition-colors">
                  <Save className="w-4 h-4 mr-2" strokeWidth={1.5} /> Save
                </Button>
                <Button variant="outline" onClick={() => { setEditing(false); loadCurriculum(selectedClass, selectedMonth); }}
                  className="rounded-full border-atelier-border">Cancel</Button>
              </>
            ) : (
              <Button data-testid="edit-curriculum-button" onClick={() => setEditing(true)} variant="outline" className="rounded-full border-atelier-red text-atelier-red hover:bg-atelier-red hover:text-white transition-colors">
                <Edit3 className="w-4 h-4 mr-2" strokeWidth={1.5} /> Edit
              </Button>
            )}
            <Button variant="outline" onClick={regen} className="rounded-full border-atelier-border text-atelier-muted">
              <RefreshCw className="w-4 h-4 mr-2" strokeWidth={1.5} /> Regenerate
            </Button>
          </div>

          {curriculum && (
            <div>
              <div className="flex items-center gap-3 mb-4">
                <h2 className="font-serif text-2xl text-atelier-ink">{curriculum.theme}</h2>
                <span className="text-atelier-muted text-sm">• {curriculum.class_label} • {curriculum.month}</span>
              </div>
              <Tabs defaultValue="1">
                <TabsList className="bg-atelier-paper rounded-full h-10">
                  {curriculum.weeks.map((w) => (
                    <TabsTrigger key={w.week_number} value={String(w.week_number)}
                      className="rounded-full data-[state=active]:bg-atelier-red data-[state=active]:text-white px-4 h-8 text-xs">
                      Week {w.week_number}
                    </TabsTrigger>
                  ))}
                </TabsList>
                {curriculum.weeks.map((w, wIdx) => (
                  <TabsContent key={w.week_number} value={String(w.week_number)} className="mt-5">
                    <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-5 gap-4">
                      {w.days.map((d, dIdx) => (
                        <DayCard
                          key={d.day_number}
                          day={d}
                          editable={editing}
                          onEdit={(blockIdx, txt) => editBlock(wIdx, dIdx, blockIdx, txt)}
                        />
                      ))}
                    </div>
                  </TabsContent>
                ))}
              </Tabs>
            </div>
          )}
        </section>

        {/* Settings bento */}
        <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <SettingCard icon={<KeyRound className="w-4 h-4" strokeWidth={1.5} />} title="Passwords">
            <PasswordChanger roles={config.roles} onDone={load} />
          </SettingCard>
          <SettingCard icon={<Megaphone className="w-4 h-4" strokeWidth={1.5} />} title="Circular">
            <Textarea data-testid="circular-textarea" value={circularText} onChange={(e) => setCircularText(e.target.value)}
              rows={5} className="rounded-xl border-atelier-border" />
            <Button data-testid="save-circular-button" onClick={async () => { await setCircular(circularText); toast.success("Circular updated"); load(); }}
              className="mt-3 rounded-full bg-atelier-red hover:bg-atelier-red-dark text-white active:scale-95 transition-colors">Save Circular</Button>
          </SettingCard>
          <SettingCard icon={<Clock className="w-4 h-4" strokeWidth={1.5} />} title="Timings">
            <TimingsEditor classes={config.classes} timings={config.timings} onDone={load} />
          </SettingCard>
          <SettingCard icon={<PaletteIcon className="w-4 h-4" strokeWidth={1.5} />} title="Theme colours" className="md:col-span-3">
            <ThemeEditor theme={config.theme} onDone={load} />
          </SettingCard>
        </section>
      </main>
    </div>
  );
}

const ActiveMonthCard = ({ cls, months, current, onChange }) => (
  <div className="bg-white rounded-2xl border border-atelier-border p-5 shadow-soft transition-transform hover:-translate-y-0.5">
    <div className="flex items-center justify-between mb-3">
      <div>
        <div className="text-[10px] tracking-[0.35em] text-atelier-muted uppercase">Class</div>
        <div className="font-serif text-xl text-atelier-ink">{cls.label}</div>
      </div>
      <div className="text-[10px] tracking-[0.3em] uppercase bg-atelier-red text-white rounded-full px-2 py-1">Live: {current}</div>
    </div>
    <Label className="text-[10px] tracking-[0.3em] uppercase text-atelier-muted">Show this month to teachers</Label>
    <Select value={current} onValueChange={onChange}>
      <SelectTrigger data-testid={`active-month-${cls.id}`} className="mt-1 rounded-xl border-atelier-border">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {months.map((m) => <SelectItem key={m} value={m}>{m}</SelectItem>)}
      </SelectContent>
    </Select>
  </div>
);

const SettingCard = ({ icon, title, children, className = "" }) => (
  <div className={`bg-white rounded-2xl border border-atelier-border p-5 shadow-soft ${className}`}>
    <div className="flex items-center gap-2 text-atelier-red mb-3">
      {icon}
      <div className="text-[10px] tracking-[0.35em] uppercase">{title}</div>
    </div>
    {children}
  </div>
);

const PasswordChanger = ({ roles, onDone }) => {
  const [role, setRole] = useState("admin");
  const [pw, setPw] = useState("");
  return (
    <div className="space-y-3">
      <Select value={role} onValueChange={setRole}>
        <SelectTrigger data-testid="pw-role-select" className="rounded-xl border-atelier-border">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          {roles.map((r) => <SelectItem key={r} value={r}>{r.replace("_", " ")}</SelectItem>)}
        </SelectContent>
      </Select>
      <Input data-testid="pw-new-input" type="text" value={pw} onChange={(e) => setPw(e.target.value)}
        placeholder="New password (min 6 chars)" className="rounded-xl border-atelier-border" />
      <Button data-testid="pw-save-button" onClick={async () => {
        if (pw.length < 6) return toast.error("Password too short");
        await changePassword(role, pw);
        setPw("");
        toast.success(`Password for ${role} updated`);
        onDone && onDone();
      }} className="rounded-full bg-atelier-red hover:bg-atelier-red-dark text-white w-full active:scale-95 transition-colors">
        Update password
      </Button>
    </div>
  );
};

const TimingsEditor = ({ classes, timings, onDone }) => {
  const [state, setState] = useState(timings);
  return (
    <div className="space-y-3">
      {classes.map((c) => (
        <div key={c.id} className="flex items-center gap-2">
          <div className="w-24 text-xs text-atelier-muted">{c.label}</div>
          <Input data-testid={`timings-${c.id}`} value={state[c.id] || ""}
            onChange={(e) => setState({ ...state, [c.id]: e.target.value })}
            className="rounded-xl border-atelier-border h-9 text-sm" />
        </div>
      ))}
      <Button onClick={async () => {
        for (const c of classes) {
          if (state[c.id] !== timings[c.id]) await setTimings(c.id, state[c.id]);
        }
        toast.success("Timings updated");
        onDone && onDone();
      }} className="rounded-full bg-atelier-red hover:bg-atelier-red-dark text-white w-full active:scale-95 transition-colors">
        Save timings
      </Button>
    </div>
  );
};

const ThemeEditor = ({ theme, onDone }) => {
  const [state, setState] = useState(theme);
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {["primary", "background", "accent"].map((k) => (
        <div key={k}>
          <Label className="text-[10px] tracking-[0.3em] uppercase text-atelier-muted">{k}</Label>
          <div className="flex items-center gap-2 mt-1">
            <input type="color" value={state[k] || "#A72424"} onChange={(e) => setState({ ...state, [k]: e.target.value })}
              className="w-10 h-10 rounded border border-atelier-border cursor-pointer" />
            <Input data-testid={`theme-${k}`} value={state[k] || ""} onChange={(e) => setState({ ...state, [k]: e.target.value })}
              className="rounded-xl border-atelier-border h-9 text-sm" />
          </div>
        </div>
      ))}
      <div className="md:col-span-3">
        <Button onClick={async () => { await setTheme(state); toast.success("Theme updated"); onDone && onDone(); }}
          className="rounded-full bg-atelier-red hover:bg-atelier-red-dark text-white active:scale-95 transition-colors">
          Save theme
        </Button>
      </div>
    </div>
  );
};
