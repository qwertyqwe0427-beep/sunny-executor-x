"""SUNNY EXECUTOR X 2.0 - 독립형 Luau 편집기 (Roblox에 코드를 주입/실행하지 않음)"""
import json, os, re, sys, tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox, simpledialog

BG, PANEL, PURPLE, FG = "#0b0910", "#171220", "#5b2a9d", "#e8e2f4"
HOME = Path(os.environ.get("APPDATA", Path.home())) / "SunnyExecutorX"
KW = "and break continue do else elseif end false for function if in local nil not or repeat return then true until while export type".split()
TOKEN = re.compile(r"(?P<comment>--\[(=*)\[.*?(?:\]\2\]|\Z)|--[^\n]*)"
                   r"|(?P<string>\[(=*)\[.*?(?:\]\4\]|\Z)|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)"
                   r"|(?P<badq>[\"'`])|(?P<number>\b\d[\w.]*)|(?P<word>\b[A-Za-z_]\w*)|(?P<br>[()\[\]{}])", re.S)

EXAMPLES = {
"aura.lua": '''-- Script / StarterPlayer > StarterCharacterScripts
local root = script.Parent:WaitForChild("HumanoidRootPart")
local light = Instance.new("PointLight")
light.Color, light.Range, light.Parent = Color3.fromRGB(150, 60, 255), 14, root
local fx = Instance.new("ParticleEmitter")
fx.Color = ColorSequence.new(light.Color)
fx.Rate, fx.Lifetime, fx.Speed = 40, NumberRange.new(1), NumberRange.new(2)
fx.Parent = root
''',
"monster_transform.lua": '''-- Script / ServerScriptService. 보라색 발판에서 E키로 변신/해제
local pad = Instance.new("Part")
pad.Size, pad.Position, pad.Anchored = Vector3.new(6, 1, 6), Vector3.new(0, 1, 10), true
pad.Color, pad.Parent = Color3.fromRGB(90, 40, 160), workspace
local prompt = Instance.new("ProximityPrompt")
prompt.ActionText, prompt.Parent = "변신", pad

prompt.Triggered:Connect(function(player)
    local character = player.Character
    if not character then return end
    local old = character:FindFirstChild("MonsterFx")
    if old then
        old:Destroy()
        character:ScaleTo(1)
        return
    end
    local fx = Instance.new("Highlight")
    fx.Name, fx.FillColor, fx.Parent = "MonsterFx", Color3.fromRGB(40, 120, 40), character
    character:ScaleTo(1.6)
end)
''',
"transform_sound.lua": '''-- Script / ServerScriptService. SOUND_ID에 사용 권한이 있는 오디오 ID 입력
local SOUND_ID = "rbxassetid://0"
game.Players.PlayerAdded:Connect(function(player)
    player.CharacterAdded:Connect(function(character)
        local sound = Instance.new("Sound")
        sound.Name, sound.SoundId = "TransformSound", SOUND_ID
        sound.Parent = character:WaitForChild("HumanoidRootPart")
        character.ChildAdded:Connect(function(child)
            if child.Name == "MonsterFx" then sound:Play() end
        end)
    end)
end)
''',
"particles.lua": '''-- Script / 원하는 Part 안에 넣기
local fx = Instance.new("ParticleEmitter")
fx.Color = ColorSequence.new(Color3.fromRGB(255, 80, 220), Color3.fromRGB(80, 40, 255))
fx.Rate, fx.Lifetime, fx.Speed = 0, NumberRange.new(0.5, 1.5), NumberRange.new(8)
fx.SpreadAngle = Vector2.new(180, 180)
fx.Parent = script.Parent
while true do
    fx:Emit(60)
    task.wait(2)
end
''',
"animation.lua": '''-- LocalScript / StarterCharacterScripts (R15 팔 흔들기, 애니메이션 ID 불필요)
local RunService = game:GetService("RunService")
local arm = script.Parent:WaitForChild("RightUpperArm")
local joint = arm:WaitForChild("RightShoulder")
RunService.Stepped:Connect(function(t)
    joint.Transform = CFrame.Angles(0, 0, math.rad(140 + math.sin(t * 8) * 25))
end)
''',
}

def lint(code):
    errors, blocks, brackets, prev = [], [], [], ""
    for m in TOKEN.finditer(code):
        kind, s = m.lastgroup, m.group()
        line = code.count("\n", 0, m.start()) + 1
        if kind == "comment":
            continue
        if kind == "badq":
            errors.append(f"{line}행: 문자열이 닫히지 않았습니다")
        elif kind == "br":
            if s in "([{":
                brackets.append((s, line))
            elif not brackets or brackets.pop()[0] != "([{"[")]}".index(s)]:
                errors.append(f"{line}행: 짝이 맞지 않는 '{s}'")
        elif kind == "word":
            before = code[:m.start()].rstrip()
            is_expr = s == "if" and (before.endswith(("=", "(", ",", "{")) or prev in ("return", "and", "or"))
            if s in ("function", "do", "repeat") or (s == "if" and not is_expr):
                # type function 선언 등 드문 문법은 검사 대상이 아님
                blocks.append((s, line))
            elif s in ("end", "until"):
                if not blocks or (blocks[-1][0] == "repeat") != (s == "until"):
                    errors.append(f"{line}행: 예상하지 못한 '{s}'")
                else:
                    blocks.pop()
        prev = s
    errors += [f"{n}행: '{s}' 블록이 닫히지 않았습니다" for s, n in blocks]
    errors += [f"{n}행: '{s}' 괄호가 닫히지 않았습니다" for s, n in brackets]
    return errors

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SUNNY EXECUTOR X 2.0"); self.geometry("1100x720"); self.configure(bg=BG)
        HOME.mkdir(parents=True, exist_ok=True)
        try: self.cfg = json.loads((HOME / "config.json").read_text("utf-8"))
        except Exception: self.cfg = {}
        self.folder = Path(self.cfg.get("folder", HOME / "scripts"))
        self.favs = set(self.cfg.get("favs", []))
        if not self.folder.exists():
            self.folder = HOME / "scripts"
            self.folder.mkdir(parents=True, exist_ok=True)
        if not self.cfg:
            for name, code in EXAMPLES.items():
                if not (self.folder / name).exists(): (self.folder / name).write_text(code, "utf-8")
            self.save_cfg()
        st = ttk.Style(self); st.theme_use("clam")
        st.configure("TNotebook", background=BG, borderwidth=0)
        st.configure("TNotebook.Tab", background=PANEL, foreground=FG, padding=(14, 6))
        st.map("TNotebook.Tab", background=[("selected", PURPLE)])
        bar = tk.Frame(self, bg=BG); bar.pack(fill="x", padx=8, pady=8)
        tk.Label(bar, text="☀ SUNNY EXECUTOR X", bg=BG, fg="#b98cff", font=("Segoe UI", 15, "bold")).pack(side="left", padx=(0, 16))
        for text, cmd in [("새 파일", self.new), ("열기", self.open), ("저장", self.save), ("다른 이름", self.save_as),
                          ("탭 닫기", self.close_tab), ("검색", self.find), ("문법 검사", self.check), ("Studio용 복사", self.copy)]:
            self.button(bar, text, cmd).pack(side="left", padx=2)
        main = tk.PanedWindow(self, bg=BG, bd=0, sashwidth=6); main.pack(fill="both", expand=True, padx=8)
        hub = tk.Frame(main, bg=PANEL); main.add(hub, width=240)
        tk.Label(hub, text="SCRIPT HUB", bg=PANEL, fg=FG, font=("Segoe UI", 11, "bold")).pack(pady=6)
        self.query = tk.StringVar(); self.query.trace_add("write", lambda *_: self.refresh())
        tk.Entry(hub, textvariable=self.query, bg=BG, fg=FG, insertbackground=FG, relief="flat").pack(fill="x", padx=8, ipady=4)
        self.list = tk.Listbox(hub, bg=PANEL, fg=FG, selectbackground=PURPLE, relief="flat", highlightthickness=0, font=("Segoe UI", 10))
        self.list.pack(fill="both", expand=True, padx=8, pady=6)
        self.list.bind("<Double-1>", lambda e: self.picked() and self.new(self.picked()))
        for text, cmd in [("★ 즐겨찾기", self.favorite), ("+ 스크립트 추가", self.add), ("삭제", self.delete), ("폴더 변경", self.choose)]:
            self.button(hub, text, cmd).pack(fill="x", padx=8, pady=2)
        right = tk.PanedWindow(main, orient="vertical", bg=BG, bd=0, sashwidth=6); main.add(right)
        self.tabs = ttk.Notebook(right); right.add(self.tabs, height=470)
        self.out = tk.Text(right, bg="#050408", fg="#9ee6b0", relief="flat", font=("Consolas", 10), state="disabled"); right.add(self.out)
        for key, cmd in [("n", self.new), ("o", self.open), ("s", self.save), ("f", self.find), ("w", self.close_tab)]:
            self.bind_all(f"<Control-{key}>", lambda e, c=cmd: (c(), "break")[1])
        self.protocol("WM_DELETE_WINDOW", self.quit_app)
        self.refresh(); self.new()
        self.log("편집기 전용 프로그램입니다. Roblox에서 코드를 실행하지 않습니다.")

    def button(self, parent, text, cmd):
        return tk.Button(parent, text=text, command=cmd, bg=PURPLE, fg=FG, activebackground="#7b3fd0",
                         activeforeground="white", relief="flat", padx=10, pady=3, cursor="hand2")
    def log(self, msg):
        self.out.config(state="normal"); self.out.insert("end", "> " + msg + "\n"); self.out.see("end"); self.out.config(state="disabled")
    def save_cfg(self):
        (HOME / "config.json").write_text(json.dumps({"folder": str(self.folder), "favs": sorted(self.favs)}), "utf-8")
    def editor(self):
        return self.nametowidget(self.tabs.select()) if self.tabs.tabs() else None
    def code(self, t): return t.get("1.0", "end-1c")

    def new(self, path=None):
        for tab in self.tabs.tabs():
            if path and self.nametowidget(tab).path == path: return self.tabs.select(tab)
        try: data = path.read_text("utf-8-sig") if path else ""
        except (OSError, UnicodeError) as e: return messagebox.showerror("열기 실패", str(e))
        t = tk.Text(self.tabs, bg=BG, fg=FG, insertbackground=FG, selectbackground=PURPLE, relief="flat",
                    font=("Consolas", 12), undo=True, wrap="none", tabs=("1c",))
        t.path = path
        t.insert("1.0", data); t.edit_reset(); t.edit_modified(False)
        for tag, color in [("kw", "#c792ea"), ("string", "#a5e075"), ("comment", "#6f6787"), ("number", "#ffb86c"), ("found", "#000000")]:
            t.tag_config(tag, foreground=color)
        t.tag_config("found", background="#ffd54f")
        t.bind("<Return>", self.indent)
        t.bind("<Tab>", lambda e: (t.insert("insert", "    "), "break")[1])
        t.bind("<KeyRelease>", lambda e: self.highlight(t))
        for ev in ("<<Paste>>", "<<Undo>>", "<<Redo>>"): t.bind(ev, lambda e: self.after(10, self.highlight, t), add="+")
        # Text 기본 Ctrl 단축키(줄 삽입 등)보다 앱 단축키를 우선
        for key, cmd in [("n", self.new), ("o", self.open), ("f", self.find)]:
            t.bind(f"<Control-{key}>", lambda e, c=cmd: (c(), "break")[1])
        self.tabs.add(t, text=path.name if path else "새 스크립트"); self.tabs.select(t)
        self.highlight(t); t.focus_set()

    def highlight(self, t):
        for tag in ("kw", "string", "comment", "number"): t.tag_remove(tag, "1.0", "end")
        for m in TOKEN.finditer(self.code(t)):
            tag = m.lastgroup
            if tag == "word": tag = "kw" if m.group() in KW else None
            if tag in ("kw", "string", "comment", "number"):
                t.tag_add(tag, f"1.0+{m.start()}c", f"1.0+{m.end()}c")
    def indent(self, e):
        t = e.widget
        line = t.get("insert linestart", "insert")
        pad = re.match(r"[ \t]*", line).group()
        bare = re.sub(r"--.*", "", line).rstrip()
        if re.search(r"(\bthen|\bdo|\belse|\brepeat|\{|\(|\bfunction\b[^()]*\([^()]*\))$", bare) and not re.search(r"\bend\b", bare):
            pad += "    "
        t.insert("insert", "\n" + pad); t.see("insert"); return "break"

    def open(self):
        p = filedialog.askopenfilename(filetypes=[("Luau", "*.lua *.luau"), ("모든 파일", "*.*")])
        if p: self.new(Path(p))
    def save(self):
        t = self.editor()
        if not t: return False
        if not t.path: return self.save_as()
        try: t.path.write_text(self.code(t), "utf-8")
        except OSError as e:
            messagebox.showerror("저장 실패", str(e)); return False
        t.edit_modified(False); self.tabs.tab(t, text=t.path.name); self.log(f"저장: {t.path}"); self.refresh(); return True
    def save_as(self):
        t = self.editor()
        p = t and filedialog.asksaveasfilename(initialdir=self.folder, defaultextension=".lua", filetypes=[("Luau", "*.lua *.luau")])
        if not p: return False
        t.path = Path(p); return self.save()
    def confirm(self, t):
        if not t.edit_modified(): return True
        self.tabs.select(t)
        ans = messagebox.askyesnocancel("저장", "변경 내용을 저장할까요?")
        return self.save() if ans else ans is False
    def close_tab(self):
        t = self.editor()
        if t and self.confirm(t):
            self.tabs.forget(t); t.destroy()
            if not self.tabs.tabs(): self.new()
    def quit_app(self):
        if all(self.confirm(self.nametowidget(x)) for x in self.tabs.tabs()): self.destroy()
    def find(self):
        t = self.editor(); q = t and simpledialog.askstring("검색", "찾을 내용:", parent=self)
        if not q: return
        t.tag_remove("found", "1.0", "end"); pos, n = "1.0", 0
        while pos := t.search(q, pos, "end", nocase=True):
            end = f"{pos}+{len(q)}c"; t.tag_add("found", pos, end)
            if not n: t.see(pos)
            pos, n = end, n + 1
        self.log(f"'{q}' 검색 결과 {n}개")
    def check(self):
        t = self.editor()
        if t:
            for msg in lint(self.code(t)) or ["기초 검사 통과 (전체 Luau 문법 검사는 아닙니다)"]: self.log(msg)
    def copy(self):
        t = self.editor()
        if t:
            self.clipboard_clear(); self.clipboard_append(self.code(t)); self.log("복사됨. Roblox Studio 스크립트에 붙여넣으세요.")

    def refresh(self):
        q = self.query.get().lower()
        self.files = sorted((p for p in self.folder.glob("*.lu*") if q in p.name.lower()), key=lambda p: (p.name not in self.favs, p.name.lower()))
        self.list.delete(0, "end")
        for p in self.files: self.list.insert("end", ("★ " if p.name in self.favs else "   ") + p.name)
    def picked(self):
        s = self.list.curselection(); return self.files[s[0]] if s else None
    def favorite(self):
        if p := self.picked(): self.favs ^= {p.name}; self.save_cfg(); self.refresh()
    def add(self):
        name = simpledialog.askstring("추가", "스크립트 이름:", parent=self)
        if not name: return
        p = self.folder / (re.sub(r'[<>:"/\\|?*]', "_", name) + ".lua")
        try: p.open("x", encoding="utf-8").close()
        except OSError as e: return messagebox.showerror("추가 실패", str(e))
        self.refresh(); self.new(p)
    def delete(self):
        p = self.picked()
        if p and messagebox.askyesno("삭제", f"{p.name} 파일을 영구 삭제할까요?"):
            p.unlink(missing_ok=True); self.favs.discard(p.name); self.save_cfg()
            for tab in self.tabs.tabs():
                t = self.nametowidget(tab)
                if t.path == p: t.path = None; t.edit_modified(True)
            self.refresh()
    def choose(self):
        d = filedialog.askdirectory(initialdir=self.folder)
        if d: self.folder = Path(d); self.save_cfg(); self.refresh()

if __name__ == "__main__":
    App().mainloop()
