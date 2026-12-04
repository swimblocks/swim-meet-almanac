# Prototypes

Static HTML prototypes of the almanac's pages, for
[`docs/design/0001-initial-design.md`](../docs/design/0001-initial-design.md). They follow
the same convention as `swimblocks/officials-admin`:

- **Prescriptive about UX.** The real site should match these screens' layout and content:
  which pages exist, what each shows, and how badges and links behave. Pixel styling isn't
  prescriptive.
- **Disposable as code.** Plain HTML/CSS with a little vanilla JS, no build step and no
  dependencies. They get deleted once the real site exists, so nothing may depend on them.
  Promoting a piece into the real site on purpose is fine; inheriting it by accident isn't.
- **A decision must not live only here.** If a prototype settles something, write it into
  a design doc.
- **All clubs, pools and meets are fictional.**

## How to open

Open `index.html` directly in a browser. There's no server or network access; every page
also works on its own.

## Pages

| Page | Shows |
|---|---|
| `weekends.html` | The main page: meets grouped by weekend, with search (working) and filters (for show). Includes empty weekends, a "Not seen since" meet and an out-of-province meet. |
| `meet.html` | A meet seen on swimming.ca: status, details, package and event file versions (earlier versions by date only, no links), clubs attending, history. |
| `meet-shell.html` | A bare-bones page for an out-of-province meet known only from club schedules. |
| `changes.html` | Recently changed meets. |

## Badges

| Badge | Meaning |
|---|---|
| Planned | Only seen on club or governing-body schedules |
| Listed | On swimming.ca |
| Sanctioned | On swimming.ca and sanctioned (if swimming.ca distinguishes this) |
| Updated <date> | The package or event file changed recently |
| Not seen since <date> | Dropped off a source that used to list it; not a claim it's cancelled |
| Out of province / Out of country | Known only from club schedules; we don't track that region's sources |

## Not prototyped yet

The coverage page, the data downloads page, and the month-calendar view (a later addition).
