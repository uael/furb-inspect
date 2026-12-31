# inspect: at the end of each program it writes down what its names hold, so a person who points at a name in it sees that
import linecache
_MAIN = vars(sys.modules["__main__"])
_SECRET = re.compile(r"(?i)key|token|secret|passw|credential|cookie|auth")
_KEYLIKE = re.compile(r"[^\s/]{25,}")  # a word of this length can be a key, and a person reads none so long
_OWN = ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp  # what has names of its own
vars(me).update({"binders": {}} | vars(me))  # who bound a name last, as [program, line]

def _many(n, what): return f"{n:,} {what}" + "s" * (n != 1)

def _short(v, deep=0):
  """A value in a few words. Only plain types tell theirs: the __repr__ of another class runs code of its own."""
  kind = type(v)
  if v is None or kind in (bool, float): return repr(v)
  if kind is int: return repr(v) if v.bit_length() < 100 else f"of {_many(v.bit_length(), 'bit')}"
  if kind is str: said = _KEYLIKE.sub("…", v[:400]); return repr(said[:60]) + "…" * (len(v) > 400 or len(said) > 60)
  if kind not in (list, tuple, dict): return kind.__name__
  left, right = {list: "[]", tuple: "()", dict: "{}"}[kind]
  if deep > 1: return left + "…" * bool(v) + right
  some = [f"{_short(k, 2)}: {'…' if _SECRET.search(str(k)) else _short(v[k], deep + 1)}" if kind is dict else _short(k, deep + 1) for k in itertools.islice(v, 4)]
  return left + ", ".join(some) + ", …" * (len(v) > 4) + right

def _holds(name, v):
  """The type of a value, and what it is."""
  kind = type(v).__name__
  if v is None: return "None"
  if isinstance(v, types.FunctionType):
    c, about = v.__code__, (v.__doc__ or "").strip().split("\n")[0]
    return f"{v.__name__}({', '.join(c.co_varnames[:c.co_argcount + c.co_kwonlyargcount])})" + f"  {_KEYLIKE.sub('…', about)}" * bool(about)
  if isinstance(v, type): return f"class {v.__name__}"
  if isinstance(v, types.ModuleType): return f"module {v.__name__}"
  if isinstance(v, Text): return f"{kind} {v.path}, {_many(len(v.splitlines()), 'line')}"
  if isinstance(v, Call): return f"{kind} {v.id}, " + ("ended" if v.done() else "still open")
  if _SECRET.search(name): return kind
  if type(v) in (bytes, bytearray): return f"{kind} of {_many(len(v), 'byte')}"
  if type(v) in (list, tuple, dict): return f"{kind} of {len(v):,}" + f": {_short(v)}" * bool(v)
  if type(v) in (set, frozenset): return f"{kind} of {len(v):,}"
  return f"{kind} {_short(v)}" if type(v) in (bool, int, float, str) else kind

def _parts(v, room, deep=0):
  """What a person opens of a value: each part with what it is, and the parts of that. room is a list of one number, the letters that are left for all of a program."""
  if type(v) is dict: some = v.items()
  elif type(v) in (list, tuple): some = enumerate(v)
  elif isinstance(v, (type, str, Call, types.FunctionType, types.ModuleType)) or type(some := getattr(v, "__dict__", None)) is not dict: return []
  else: some = some.items()
  made, all_ = [], len(some) if hasattr(some, "__len__") else len(v)
  for k, x in some:
    if len(made) == 12 or room[0] < 0: made.append(["…", f"{all_ - len(made):,} more", []]); break
    k = k if type(k) is str else _short(k, 2)
    k, said = _KEYLIKE.sub("…", k)[:40], _holds(k, x)[:120]
    room[0] -= len(k) + len(said)
    made.append([k, said, [] if deep > 1 or _SECRET.search(k) else _parts(x, room, deep + 1)])
  return made

def _places(code):
  """Each name of a program at its line and column, and the lines that bind it. What a def or a comprehension has for itself is left out."""
  rows, at, binds = code.split("\n"), {}, {}
  def put(name, line, col, new):
    at.setdefault(line, []).append([len(rows[line - 1].encode()[:col].decode()), name])
    if new: binds.setdefault(name, []).append(line)
  def into(node, own):
    for s in ast.iter_child_nodes(node):
      inner = own
      if isinstance(s, _OWN):
        those = [*ast.walk(s)]
        inner = own | {x.arg for x in those if isinstance(x, ast.arg)} | {x.id for x in those if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
        inner -= {name for x in those if isinstance(x, ast.Global) for name in x.names}
        if hasattr(s, "name") and s.name not in own: put(s.name, s.lineno, rows[s.lineno - 1].encode().find(s.name.encode(), s.col_offset + 4), True)
      elif isinstance(s, ast.alias) and s.name != "*":
        name = s.asname or s.name.partition(".")[0]
        put(name, s.lineno, s.end_col_offset - len(name.encode()) if s.asname else s.col_offset, True)
      elif isinstance(s, ast.Name) and s.id not in own: put(s.id, s.lineno, s.col_offset, isinstance(s.ctx, ast.Store))
      into(s, inner)
  into(ast.parse(code), set())
  return at, binds

@on("done")
async def _ended(id, *_):
  """A program ends with no event, so this waits for it. Its end is one line in a file of the project, which look.py reads."""
  if not (task := running.get(id)): return
  await asyncio.wait([task])
  try: at, binds = _places("".join(linecache.getlines(id)))
  except SyntaxError: return
  held_, room = {}, [2500]
  for name in dict.fromkeys(name for row in at.values() for _, name in row):
    v = _MAIN.get(name, _MAIN["__builtins__"].get(name))
    if name not in _MAIN and not isinstance(v, types.FunctionType): continue  # a word of Python itself
    by = [me.binders[name]] if name in me.binders else [] if name in _MAIN else [[v.__module__, 0]]
    held_[name] = [_holds(name, v)[:300], [] if _SECRET.search(name) else _parts(v, room), by + [[id, line] for line in binds.get(name, ())]]
  me.binders |= {name: [id, lines[-1]] for name, lines in binds.items()}
  text = json.dumps({"at": {n: sorted(one for one in row if one[1] in held_) for n, row in at.items()}, "names": held_}, ensure_ascii=False)
  await bash('mkdir -p "$FURB_PROJECT/reader" && cat >> "$FURB_PROJECT/reader/$FURB_SESSION"', f"{id}\t{text}\n", ok=None)

@on("begin")
async def _ends(*_):
  """A person points at the last 200 programs of a session, and at none of a session that rested for a month."""
  await bash('cd "$FURB_PROJECT/reader" 2>/dev/null || exit 0; find . -type f -mtime +30 -delete; [ -f "$FURB_SESSION" ] && [ $(wc -l < "$FURB_SESSION") -gt 200 ] && tail -n 200 "$FURB_SESSION" > ".$FURB_SESSION" && mv ".$FURB_SESSION" "$FURB_SESSION"', ok=None)
