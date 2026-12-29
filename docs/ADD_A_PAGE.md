# Add a box, a link or a page

Every map is drawn from three plain files. No page writes its own text.
The same steps work for any place, and a new place only adds a folder and a config file.

## 1. Add a box

Open `config/library/nodes.toml` and add one `[[node]]`:

```toml
[[node]]
id = "us.example"
label = "Short name"
home = "#/us/rates"          # the page that owns this box
what = "One sentence, up to 32 words."
principle = "Why it behaves this way, up to 38 words."
sure = "How sure the figure is, up to 2 sentences."
leg = "US.S6.UST_10Y"        # optional: the stored series that fills the value
```

`id` is lowercase and unique. `home` is the route of an object page in `config/objects/`.
One box is shared by every map that lists it, so write it once.

## 2. Add a link

Open `config/library/links.toml` and add one `[[link]]`:

```toml
[[link]]
id = "us.example>us.infl"
from_node = "us.example"
to_node = "us.infl"
sign = 1             # 1 means the same way, -1 means opposite ways
kind = "hypothesis"  # "identity" only for arithmetic; everything else is theory
why = "One sentence on why it should hold."
wrong_if = "What would prove it wrong."
can_fool_you = "What else moves it."
lag = "6 months"
basis = "source or note"
```

A theory link stays dotted until a trial row supports it. Only arithmetic is solid.

## 3. List the columns on a page

Open `config/objects/<ID>.toml` and edit `[map]`:

```toml
[map]
anchor = "us.y10"
columns = [
  ["us.output", "us.infl"],   # causes on the left
  ["us.y10", "us.curve"],     # anchor and effects on the right
]
links = ["us.example>us.infl"]
```

Every box must exist in `nodes.toml` and every link id in `links.toml`.
The anchor is the one larger box. A page lists only what it needs.

## 4. Build and run the test

```
python -c "from desk import cli; cli.main(['export'])"
cd site && npm run build && cd ..
python -m pytest tests/test_step8b.py -q
```

The test checks every box, link and page in `config/` against the exported library.
