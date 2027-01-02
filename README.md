# Inspect

Shows what the model thinks and what values its programs held. A row tells you when the model made up a result, and a link to a file opens in the window.

<img src="window.webp" width="760" alt="A program of an agent, opened in the conversation. Below the line that sets the name prices stand its type, its value and its three parts, apple, bread and milk.">

It's a kit for [furb](https://github.com/uael/furb). In a session, type:

```
/install inspect
```

There is nothing to type. These four things show up while you work:

**Thoughts:** while a model thinks, one row shows its last words. Click it to read everything.

**Values:** open a program in the conversation and point at a name in it. You see its type, its value and the line that set it. Click to open its parts, or right-click to copy it.

**Made-up results:** a model sometimes writes the result of a command itself, or calls a tool that it doesn't have. furb cuts the reply there. When nothing before it could run, a row says so.

**Files:** click a link to a text file to read it in the window, at the line that the link names. `esc` goes back, and `o` opens the file in its own program.

## Limits

- Values are there once a program has finished, and only for its own names, not for those inside a function.
- You see up to 12 parts of a value, three levels deep.
- A name such as `key`, `token` or `password` shows its type and never its value.
- Values are kept for the last 200 programs of a session. Thoughts are gone when you close the window.
- A file over 400 kB, or one that isn't text, doesn't open.
