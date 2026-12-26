"""reader: what he reads of the work when he looks into it: what a model thinks, what a name in a program holds, where a model made something up, a text behind a link, and where he left off."""

def texts(node):
  """Each paragraph of a widget."""
  if node[0] == "t": yield node
  else:
    for one_ in node[2] if node[0] in "cr" else node[2:]: yield from texts(one_)
def opens(a, name): return f"open {a.key}|{name}"  # a press on it opens or folds the thing of that name, and folds has it
def is_open(a, name): return folds.get(f"{a.key}|{name}")

# What the model thinks: one row with its last words while it does, and above its program once he opened that.

thought = {}  # all that was thought for a program, as long as this window stands
@on("grows")
def _(x):
  if x.get("thinks"): thought[x["in"], x["name"]] = (thought.get((x["in"], x["name"]), "") if x["from"] else "") + x["text"]
def tokens(said): return f"~{size(max(1, len(said) // 4))} tokens"  # nobody counts them while they come
def whole(a, said): return box(markdown(said), edge="none", left=4, inset=2) if is_open(a, "thinks") else None

@draws("writes")
def writes(below, a):
  node, said = below(), thought.get((a.talk.id, a.name))
  head = next((one_ for one_ in texts(node) if one_[2] and one_[2][0][0] == "Thinking"), None) if node and said else None
  if not head: return node
  head[1]["on"] = opens(a, "thinks")
  head[2].append([f"   {tokens(said)}   ", "dim"])
  line, room_ = " ".join(unmarked(said[-2000:]).split()), me.width - 2 * edge() - 4 - measured(head[2]) - measured(head[1].get("right") or [])
  if room_ > 8 and not is_open(a, "thinks"): head[2].append([line if len(line) <= room_ else "…" + line[1 - room_:].partition(" ")[2], "faint"])
  return column(node, whole(a, said))

@draws("program")
def program(below, a):
  node, said = below(), thought.get((a.talk.id, a.name))
  if not node or not said or not is_open(a, "") or a.end is None: return node
  first = short(unmarked(said[:400]), max(8, me.width - 2 * edge() - 40))
  return column("", text(("Thought  ", "dim"), (tokens(said) if is_open(a, "thinks") else first, "faint"), lead=icon("open" if is_open(a, "thinks") else "folded"), cut=True, left=2, on=opens(a, "thinks")), whole(a, said), node)

# Where a model wrote what the world alone can say. kits/providers/ask.py ends its reply there with one of these lines.

MADE_UP = re.compile(r"(?m)^(?:# furb ended this reply here|raise Refused\('(You have no tools)?)")
@draws("empty")
def empty(below, a): return below() and not MADE_UP.search(a.code)
@draws("programs")
def programs(below, those):
  found = [m for a in those if isinstance(a, Act) and a.kind == "reply" and (m := MADE_UP.search(whole_code(a)))]
  return column(below(), *[text((f"The model {'called a tool that it does not have' if m[1] else 'made up a result'} here. furb cut it, and the agent goes on", "dim"), lead="  ", most=3, left=2) for m in found]) if found else below()

# The names in a program. The agent wrote down what each one held when its program was over, and where it stands.

known = {}
def held(a):
  """What the names of a program that is over held, once that is written."""
  key_ = a.talk.id, a.name
  if key_ not in known and a.end is not None and (got := look("reader", "held", *key_, every=3 if me.now - a.end < 20 else 1e9)): known[key_] = got
  return known.get(key_) or {"at": {}, "names": {}}
def bound(a, n, by):
  """Who gave a name what it held at a line: the last that did it before, or on that line."""
  those = [one_ for one_ in by if one_[0] != a.name or one_[1] <= n] or by
  if not those: return ""
  who, line = those[-1]
  other = a.talk.acts.get(who)
  return f"set by line {line}" + ("" if who == a.name else f" at {clock(other.at)}" if other else f" of {who}") if line else f"of {who}"
def pointed(rest):
  program_, n, name = rest.split(" ")
  a = view.talk.acts[program_]
  return a, int(n), name, held(a)["names"][name]
def tells(rest):
  a, n, name, (said, parts, by) = pointed(rest)
  way = f"   {bound(a, n, by)}   click to {'close' if is_open(a, f'{n} {name}') else 'open'}"
  return f"{name}: {short(said, max(12, me.width - 2 * edge() - len(name) - len(way) - 6))}{way}"
@press("name", tip=tells)
def _(rest): a, n, name, _ = pointed(rest); presses(opens(a, f"{n} {name}"))
@menu("name")
def _(rest):
  a, n, name, (said, *_) = pointed(rest)
  return [(name, None), ("close it" if is_open(a, f"{n} {name}") else "open it", lambda: presses(opens(a, f"{n} {name}"))), ("copy its name", lambda: copy(name)), ("copy what it held", lambda: copy(said))]

@draws("line")
def line(below, a, n, row_):
  row_, *under = below() or [row_]
  made_, at, those = [], 0, held(a)
  for said, *look_ in row_:
    here, end = 0, at + len(said)
    for col, name in those["at"].get(str(n), ()):
      if not at + here <= col < end or not said.startswith(name, col - at): continue
      made_ += [[said[here:col - at], *look_], [name, look_[0], f"name {a.name} {n} {name}"]]
      here = col - at + len(name)
    made_.append([said[here:], *look_]); at = end
  for name in dict.fromkeys(name for _, name in those["at"].get(str(n), ())):
    if is_open(a, f"{n} {name}"):
      said, parts, by = those["names"][name]
      under += [text((name, "bold"), (f"  {said}", "dim"), lead="     ", right=(f"   {bound(a, n, by)}", "faint"), on=f"name {a.name} {n} {name}"), *inside_of(a, f"{n} {name}", parts, 7)]
  return [[p for p in made_ if p[0]], *under]
def inside_of(a, path, parts, deep):
  """The parts of a value one below the other, of which each opens too."""
  for n, (part, said, more_) in enumerate(parts):
    name = f"{path}.{n}"
    yield text((part, ""), (f"  {said}", "dim"), lead=[" " * deep, icon("open" if is_open(a, name) else "folded") if more_ else "  "], cut=True, on=opens(a, name) if more_ else "")
    if more_ and is_open(a, name): yield from inside_of(a, name, more_, deep + 2)

# A text behind a link stands whole in the place of the talk. All else goes to its own program.

reading = state("reading", those=[])  # the texts that he opened, each from the one before: [the places where it can stand, the line that the link names]
TEXTS = {*LANGUAGES, *"txt text log csv tsv ini cfg conf env lock xml sql rst adoc org tex license readme changelog makefile dockerfile justfile".split()}
@press("file", "link")
def _(where):
  m = re.fullmatch(r"(?:file://)?(.*?)(?:(?::|#L)(\d+)(?:[:-]L?\d+)*|#[^/]*)?", where)
  path, name = m[1].replace("%20", " "), m[1].rpartition("/")[2].lower()
  if "://" in path or name.rpartition(".")[2] not in TEXTS: return False
  inside_ = keys.on == "Reader" and one("Reader").got() or {}
  beside_ = [f"{inside_['path'].rpartition('/')[0]}/{path}"] if inside_ and path[:1] not in "/~" else []  # a link in a text counts from the folder of that text
  those = [*(reading.those if inside_ else []), [[*beside_, path], int(m[2] or 0)]]
  show_view("Reader")
  reading.those = those
  one("Reader").begins()

class Reader(Page):
  to = 0
  def got(self):
    """The path and the text that the session gave, or why there is none."""
    return look("reader", "text", reading.those[-1][0], view.talk.state.get("cwd") or me.folder) if reading.those else {"path": "", "why": "Nothing is open"}
  def begins(self): self.skip, self.to = 0, reading.those[-1][1]; me.laid.pop("page Reader", None)
  def lines(self): return self.got()["text"].rstrip("\n").expandtabs(4).split("\n")
  def head(self):
    got = self.got() or {}
    folder, _, name = homed(got.get("path", "")).rpartition("/")
    return text((folder + "/" * bool(folder), "faint"), (name, "bold"), (f"   {many(len(self.lines()), 'line')}" if "text" in got else "", "faint"), left=2, cut=True)
  def draw(self):
    if self.to and "text" in (self.got() or {}):  # the rows above the line that the link names, of which a long one takes several
      wide = me.width - 2 * edge() - 7
      self.skip, self.to = max(0, sum(1 + len(one_) // wide for one_ in self.lines()[:self.to - 1]) - me.room // 3), 0
      me.laid.pop("page Reader", None)  # that was the row which said that it loads
    return super().draw()
  def body(self):
    got, line_ = self.got(), reading.those[-1][1] if reading.those else 0
    if not got: return [text(*shine("loading", "dim"))]
    if "why" in got: return [text((f"{got['why']}: {homed(got['path'])}", "warn"))]
    ending = got["path"].rpartition(".")[2].lower()
    if LANGUAGES.get(ending) == "markdown" and not line_: return [markdown(plain(got["text"]))]
    made_ = [*fenced(plain("\n".join(self.lines())), ending)[2]]
    if 0 < line_ <= len(made_): _, how, those = made_[line_ - 1]; made_[line_ - 1] = ["t", {**how, "fill": "mark"}, those]
    return made_
  def keys(self): return [("esc", "back", self.ends), ("o", "open in its own program", lambda: do("open", self.got()["path"]))] + [k for k in super().keys() if k[0] != "esc"]
  def ends(self):
    reading.those = reading.those[:-1]
    if reading.those: self.begins()
    else: keys.on = ""

# Where he stopped to read: when he comes back, a line stands above the first thing that came since.

looked = state("looked", row=0, at=0.0, mark=0, since=0.0, away=True)  # the last row that he saw, and the one below which the line stands
@on("focused")
def _(here):
  if not here: looked.at, looked.away, me.dirty = me.now, True, True
left = {"": ""}  # when he went on from each session in this window, and under no name the one that he sees
@on("view")
def _(id): left[left[""]], left[""], looked.away = me.now, id, True
@on("says")
def _(said): looked.mark = 0  # who answers has read it
def newer(one_, row_): return any((x.place if x.place < 1 << 60 else x.row) > row_ for x in (one_ if isinstance(one_, list) else [one_]))
@draws("room")
def room(below):
  node, t = below(), view.talk
  if node[0] != "f" or not t.come: return node
  if me.focused and not state("place").key:  # he looks, and at the end of the page
    at = max(looked.at, left.get(view.id, 0))
    if looked.away and looked.row and me.now - at >= settings["after"] and any(newer(one_, looked.row) for one_ in page()): looked.mark, looked.since = looked.row, at
    if looked.away or looked.row != t.last or me.now - looked.at >= 30: looked.row, looked.at, looked.away = t.last, me.now, False  # at each draw it would ask for the next one, without end
  first = next((key_of(one_) for one_ in page() if newer(one_, looked.mark)), None) if looked.mark else None
  for one_ in node[2]:
    if one_[0] == first: one_[1] = column("", text((f"New since {clock(looked.since)} ", "accent"), rest=("─", "line"), left=2, inset=2), one_[1])
  return node
