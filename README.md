# Reading the work, a kit of [furb](https://github.com/uael/furb2)

What an agent does, opened where you look: what a model thinks, what a name in a program holds, where a model made something up, the text behind a link, and where you stopped reading.

To begin, type `/install uael/furb-reader`.

- While a model thinks, one row shows its last words and about how many tokens it wrote. A press opens all of it, and it stays above that program as long as the window stands.
- Point at a name in an open program: you read its type, what it holds and which line set it. A press opens its parts. What is named like a key, a token or a password tells its type alone.
- One row says where a model made up a result or called a tool that it does not have. furb cut it there.
- A press on a link to a text shows it in the window, at the line that the link names. esc leads back, `o` opens it in its own program.
- After a minute away, "New since 14:02" stands above what came meanwhile. `/config kits.reader.after` sets how long.

`check.py` holds each of these five, each with a planted fault. In the folder of furb: `PYTHONPATH=check uv run -q --no-project -p 3.14 --with pyte python -B ~/.furb/home/kits/reader/check.py`
