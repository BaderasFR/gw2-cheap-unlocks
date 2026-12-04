# Le Dénicheur · Guild Wars 2

[🇫🇷 Français](README.md) · 🇬🇧 English

> Find the cheapest unlocks on your Guild Wars 2 account, and save your valuable items for what really matters.

A tool that connects to your **Guild Wars 2** account (through a read-only API key) and tells you, among the unlocks you don't own yet, **which ones are quick or cheap to get**.

## Why

Some items, such as the **Guaranteed Wardrobe Unlock** (*Déverrouillage de garde-robe garanti* in French), are used to unlock skins. Spending one on a skin you could get for a few silver is a waste: better keep them for rare skins. Le Dénicheur shows you the cheapest route for every missing unlock, so you can complete your collection without wasting anything. It also helps you prepare your collection ahead of a possible future Hall of Monuments-style feature, should the series offer one.

## What it analyzes

- Weapon and armor skins, miniatures, dyes, gliders, finishers, outfits, mount skins, **mail carriers** and **novelties**.
- For every missing unlock, it compares **buying directly on the Trading Post** with **the crafting cost** (ingredients bought on the Trading Post, intermediate items included), and keeps the cheaper option.
- **Achievement rewards**: unlocks granted by achievements you haven't finished, sorted from most to least advanced, with the requirement, your progress and, if the item exists on the Trading Post, its buy price.

The result is a **visual report**, `gw2_cheap_unlocks_report.html` (cards, tabs, search, filters, sorting), which opens in your browser.

## Installation

1. Install **Python 3.8 or newer** from [python.org](https://www.python.org/downloads/). On Windows, tick **"Add Python to PATH"** during installation.
2. Download `gw2_cheap_unlocks.py` and put it, for example, on your desktop.
3. No other installation is needed.

## Create your API key

1. Log in at [account.arena.net](https://account.arena.net) → **Applications** → **New Key**.
2. Give it a name (for example "Dénicheur").
3. Tick only the **`account`**, **`unlocks`** and **`progression`** permissions (the last one is used to read your achievements; without it the tool still works but skips achievement rewards).
4. Copy the generated key.

## Usage

Open a terminal (PowerShell or Command Prompt) in the script's folder, then run:

```
python gw2_cheap_unlocks.py YOUR_API_KEY --lang en
```

The first run takes a few minutes (loading items, prices, recipes and achievements); later runs are much faster thanks to the local cache. The report then opens in your browser. With `--lang en`, item names and the interface are in English and every card links to the [English wiki](https://wiki.guildwars2.com/).

### Options

| Option | Effect |
|---|---|
| `--lang en` / `--lang fr` | Language of item names, interface and wiki (`fr` by default, so remember `--lang en`; `en` links to the English wiki) |
| `--max-gold 5` | Only shows what costs at most 5 gold (without this option: no limit) |
| `--csv` | Also writes the CSV files (see below) |
| `--refresh` | Ignores and rebuilds the local cache (see below) |
| `--no-open` | Does not open the report automatically |

The older name `--max-or` still works.

You can also store the key in an environment variable instead of typing it:

```
$env:GW2_API_KEY="YOUR_API_KEY"      # PowerShell
python gw2_cheap_unlocks.py --lang en
```

## Local cache

To make later runs much faster, the tool keeps data that rarely changes in a cache: items, recipes, skins and achievements. It is saved in a file `gw2_cheap_unlocks_cache_en.json` (or `_fr.json`) **next to the script**.

- The **first run** is the slowest; after that only new entries are downloaded.
- **Trading Post prices are never cached**: they are always fetched fresh.
- The cache is rebuilt automatically every **14 days**, or on demand with `--refresh`.
- It contains **no data from your account** and not your key. You can delete it safely.

## Recipes: colour code

Crafts are shown **even if you don't know the recipe**, but every card states clearly where you stand:

- 🟢 **green**: recipes known, you can craft the item (recipe unlocked on your account, or learned automatically);
- 🔴 **red**: "N recipe(s) to unlock" (the item itself or one of its components). If a craft using your recipes exists, its price is shown below.

The **"Known recipes only"** checkbox recalculates prices using only your recipes: everyone can choose. Crafting level is not checked (the profession and required level are shown on the card).

## Chat link

Every card has a **🔗 Copy link** button: it copies the item's code (like `[&AgH1WgAA]`). Paste it into the in-game chat to find the item, for example to look it up on the Trading Post.

## Windows version (.exe)

No Python needed: run **`LeDenicheur.exe`** with a double-click. The tool asks for the language and your API key (paste it with a right-click; it stays visible while you type, then the screen is cleared), then opens the report. The cache is created next to the `.exe`.

- Download it from the repository's **Releases** on GitHub.
- Windows or your antivirus may warn about an unknown executable (common with PyInstaller-built tools). The full source code is in the repository: you can also simply use the Python script.
- **Maintainer:** the executable is built with `build_exe.bat` on a Windows PC, or automatically via GitHub (*Actions* tab → *Build Windows exe*, or by publishing a tag like `v1.0.0`).

## The report and the CSV files

By default the tool generates **only the HTML report**, which is the most convenient to browse. CSV files are available **on demand**:

- **From the report:** the **⬇ CSV** button exports the tab you are viewing, with your filters and sorting applied.
- **From the command line:** `--csv` writes `gw2_cheap_unlocks.csv` (buy or craft), `gw2_cheap_unlocks_achievement.csv` (achievement rewards).

Each card in the report links to the wiki in the language you chose.

## Limitations

- Prices are Trading Post prices **at the time you run the tool** (instant-buy price).
- Achievement rewards are not priced in gold: the tool measures progress. Random rewards (chests) and rewards that aren't items (titles, masteries) are not listed.
- Unlocks obtained other ways (gem store, wallet currencies, events…) are not covered.
- The crafting cost ignores recipes that need an ingredient not purchasable on the Trading Post (account-bound items, vendors, currencies other than coins).
- The script checks whether you know the recipe (colour code), but not your crafting level: the profession and required level are shown to help you.
- An achievement marked "Done" whose reward isn't unlocked may be waiting in your mail or inventory.

## Security

- The script **only reads** your data and sends your key only to the official API (`api.guildwars2.com`). The full code is readable.
- The HTML report and the CSV files **never contain your key**.
- **Never share your key** in a comment, a Discord message or a screenshot. If it happens, delete it on account.arena.net and create a new one.

## Common problems

- **`python` is not recognized**: reinstall Python with "Add Python to PATH" ticked, or try `py gw2_cheap_unlocks.py YOUR_API_KEY --lang en`.
- **`Permission denied` on a file**: it is open in Excel or a browser. The script then writes a timestamped copy; you can also close the file and run again.
- **API error 401 or 403**: the key is wrong or lacks the `account`, `unlocks` and `progression` permissions.
- **A result looks wrong**: export the CSV, note the "Item ID" column and report it with that ID.

## Disclaimer

Unofficial community tool, not affiliated with ArenaNet or NCSOFT. Guild Wars 2 is a trademark of NCSOFT.
