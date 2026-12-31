"""What the window of inspect asks of the machine of the session."""
import json, os

def held(session, program):
  """What the names of a program held at its end, and where they stand in it."""
  path = os.path.join(os.environ["FURB_PROJECT"], "reader", session)
  if not os.path.exists(path): return None
  with open(path, encoding="utf-8") as file: rows = file.readlines()
  return next((json.loads(row.partition("\t")[2]) for row in reversed(rows) if row.startswith(program + "\t")), None)

def text(paths, folder):
  """The text at the first of these paths that is there, or why it cannot be shown."""
  paths = [os.path.join(folder, os.path.expanduser(one)) for one in paths]
  path = os.path.normpath(next(filter(os.path.isfile, paths), paths[-1]))
  if not os.path.isfile(path): return {"path": path, "why": "It is not there"}
  if os.path.getsize(path) > 400_000: return {"path": path, "why": "It has %.1f MB, too much for this page" % (os.path.getsize(path) / 1e6)}
  try:
    with open(path, encoding="utf-8") as file: return {"path": path, "text": file.read()}
  except (OSError, ValueError) as why: return {"path": path, "why": "It is no text" if isinstance(why, ValueError) else str(why)}
