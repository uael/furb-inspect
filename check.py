"""What the kit reader holds, each on the real furb with a planted fault. In the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 --with pyte python -B kits/reader/check.py"""
import pathlib, re
from play import prove, root

MADE_UP = re.findall(r'"((?:# furb ended|raise Refused)[^"]*)"', (root / "kits/providers/ask.py").read_text())  # each line with which furb ends what a model made up
GO = "type go\nkey enter\nsee/20 Done\n"
FILES = r"""$ mkdir -p src docs && for n in $(seq 1 3000); do echo "fn row_$n() -> usize { $n } // the row $n"; done > src/log.rs && printf "# The door\n\nIt is red, see [the rows](../src/log.rs#L40).\n\n| Door | Color |\n|---|---|\n| front | red |\n" > docs/a.md
model say("See [the log](src/log.rs:1200) and [the page](docs/a.md), or [a site](https://example.com/a.md).")
"""
PROGRAM = r"""model door = {"color": "red", "token": "abc", "parts": [1, 2]}\napi_key = "sk-" + "123"\ngot = await bash("echo hi")\ndoor["color"] = got.strip()\nsay("It hangs")
"""

prove(str(pathlib.Path(__file__).parent), {
  "thinks": ("reader window 9 | While a model thinks one row shows its last words and its tokens, and a click opens all of it\nmodel thinks The handle comes first. " + "Then the door gets its paint. " * 8 + "At last I hang it.\\npause 5\\nsay(\"over\")\n"
    "open 70x28\ntype go\nkey enter\nsee/9 tokens …\nsee At last I hang it.\ngone The handle\npress Thinking\nsee The handle comes first.\nsee/20 over", ('head[1]["on"] = opens(a, "thinks")', "pass")),
  "names": ("reader window 9 | A name in a program tells under the pointer its type, what it holds and who bound it, never a key, and a press opens its parts\n" + PROGRAM + "open\n" + GO
    + "press Ran echo hi\npoint door\nsee/9 door: dict of 3: {'color': 'hi', 'token': …\nsee set by line 1\npoint api_key\nsee api_key: str set by line 2\ngone sk-123\npress door\nsee parts list of 2: [1, 2]\npress list of 2\nsee 0 int 1", ('press("name"', 'press("none"')),
  "second-button": ("reader window 9 | The second button on a name in a program copies it or what it held, and opens it\n" + PROGRAM + "open\n" + GO
    + "press Ran echo hi\npoint door\nsee/9 door: dict of 3\nmenu door\nsee Copy its name\nsee Copy what it held\npress Open it\nsee parts list of 2: [1, 2]", ('@menu("name")', '@menu("none")')),
  "made-up": ("reader window 9 | When a model made up a result, one row says so at that place\n" + "".join(f'model await bash("echo hi")\\n{line}\n' for line in MADE_UP[:2]) + "open 70x28\n"
    "type one\nkey enter\nsee/20 The model called a tool that it does not have here.\nsee/20 The model made up a result here. furb cut it", ("# furb ended this reply here", "# none")),
  "talked": ("reader window 9 | What agents say to each other between two programs stands in one row with them\nbegin painter\nwait 1\nmodel await bash('echo one')\\nsay('Paint it red', 'painter')\\nprint('so')\nmodel say('It is over')\nopen 120x40\nwindow 1\npress main\n" + "type go\nkey enter\nsee/20 talked with painter\npress talked with painter\nsee/9 Paint it red\nwait 1\nsee talked with",
    ('isinstance(a, Act) and a.kind == "reply"', 'a.kind == "reply"')),
  "link": ("reader window 9 | A link to a text opens whole in the window, and esc leads back\n" + FILES + "open 70x28\n" + GO
    + "press the log\nsee/9 the row 1200\nsee 3000 lines\nkey esc\nsee a site\npress the page\nsee/9 front red\npress the rows\nsee/9 the row 40\nkey esc\nsee front red\nkey esc\nsee a site", ("if reading.those: self.begins()", "if None: self.begins()")),
  "still": ("""reader window 9 | A window in which nothing happens writes nothing
open
type one
key enter
see/20 heard: one
wait 1
holds/20 cksum "$FURB_HOME"/index* > ../was; sleep 2; cksum "$FURB_HOME"/index* | cmp -s - ../was""", ("looked.at >= 30", "looked.at >= 0")),
  "mark": ("""reader window 9 | A mark shows where he last looked, so he reads on from there
do {"do": "set", "name": "kits.reader.after", "value": 1, "place": "person"}
open
type one
key enter
see/20 heard: one
wait 1
key blur
wait 2
say two
window 1
see/20 heard: two
key focus
see heard: one New since
type three
key enter
see/20 heard: three
gone New since""", ("looked.mark, looked.since = looked.row,", "_, looked.since = looked.row,")),
})
