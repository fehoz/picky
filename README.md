# picky
Picky is the app you open when six people cannot agree on who pays for coffee, whose turn it is to present, or which restaurant gets the vote tonight.

You type the contenders, press a button, and a big name appears in the middle of the window. That is the whole idea. The rest of this page explains the small details that keep it fair and tidy.

## Quick start

```
python3 app.py
```

Python 3.8 or newer, with tkinter, is all it needs. If you downloaded the release bundle, use `python3 picky.pyz` instead. No packages to pull in.

1. Type or paste one option per line in the big text area.
2. Press **Pick** (or Ctrl+Enter).
3. Read the winner.

## Two ways to draw

### Fresh draw every time

Switch off **No repeats**. Every press chooses uniformly from the whole list, so the same name can come up twice in a row. That is correct behaviour for something like "heads or tails" or "which pizza topping".

### Round-robin with no repeats

Leave **No repeats** ticked, which is the default. Each pick removes the winner from a hidden pool. The status line under the buttons tells you how many names are still waiting. When the pool runs dry picky says so and refills it from the current list, so you can keep going for as many rounds as you like.

This mode is the right one for turns: who speaks next in a stand-up, who cleans the kitchen, which student answers the question.

Editing the list while you work resets the pool, because the app cannot know whether your edit changed who should still be in the running. The **Reset pool** button does the same thing by hand, and so does toggling the checkbox.

## Saved lists

The left column holds lists you have named. Use it for the groups you keep coming back to: "Team", "Lunch spots", "Board games".

- **Save list as...** asks for a name and stores the current lines under it. Saving with an existing name overwrites that list.
- Clicking a name in the column loads it into the editor.
- **Delete list** removes the highlighted one after a confirmation.
- Names are capped at 40 characters and sorted alphabetically without regard to case.

What is in the editor, even when you have not saved it under a name, is remembered when you quit, so a half-written list is still there tomorrow.

## Other conveniences

- **Shuffle lines** rewrites the editor in a random order. Handy for printing a seating plan or a speaking order that everyone sees at once.
- Blank lines and stray spaces are ignored; "  Ana  " and "Ana" are the same entry. Two identical lines are treated as two separate tickets, so repeat a name on purpose to give it better odds.
- If the list is empty, you get a polite message and nothing else happens.

## Shortcut keys

| Keys | What happens |
|---|---|
| Ctrl+Enter | Pick |
| Ctrl+R | Reset the pool |
| Ctrl+S | Save the list under a name |
| Ctrl+D | Delete the highlighted saved list |
| Ctrl+M | Shuffle the lines |
| Ctrl+Q | Save and quit |

## Where it keeps things

A single JSON file called `lists.json`:

- Linux and macOS: `~/.config/picky/lists.json`
- Windows: `%APPDATA%\picky\lists.json`

It contains your named lists, the state of the No repeats checkbox, the name of the list you last used and the unsaved text in the editor. It is plain, indented JSON, so you can back it up, sync it, or edit it in any text editor. If the file is damaged, picky starts with an empty set instead of crashing.

## A few worked situations

**Choosing a presenter for the next four Fridays.** Paste the team, keep No repeats on, and press Pick once a week. Nobody speaks twice until everyone has gone. Because the pool lives in memory, leave the window open or note the names already used.

**Deciding where to eat.** Save your usual places as "Lunch spots". Switch No repeats off, since a place that wins today is still a perfectly good candidate tomorrow.

**Splitting a class into presentation order.** Type the names, press Shuffle lines, and read the list top to bottom. No picking needed, because the shuffle is the decision.

## What it does not do

- It uses Python's standard `random` module. That is fine for choosing a lunch spot and not meant for anything where the outcome has legal or financial weight.
- No weights. To favour someone, list them more than once.
- No animation or spinning wheel; the answer simply appears.
- The pool of unpicked names lives only in memory. Closing the app starts a new round.
- Options are single lines; there is no way to attach notes to a name.

## Questions people ask

**Is it really random?**
Yes in the everyday sense. Each draw uses a fresh call to `random.choice`, and the interpreter seeds itself from the operating system.

**I added a name midway through a round. Where did it go?**
Editing resets the pool, so the new name is in the next draw along with everyone else, including people already picked this round.

**Can two people use the same saved lists?**
Copy `lists.json` between machines. Merging is manual.

## Ideas for later

- Import and export a list as a plain text file.
- Optional weights, written as `Name x3`.
- A history of the last few winners.
- Large display mode for projecting on a screen.

## License

MIT, see LICENSE.
