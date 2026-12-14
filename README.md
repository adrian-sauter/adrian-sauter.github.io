# adrian-sauter.github.io

Source of my personal website: **https://adrian-sauter.github.io**

Built with Jekyll on the [al-folio](https://github.com/alshedivat/al-folio) theme, v1.2 (MIT license, see [LICENSE](LICENSE)).
The theme code is not copied into this repo: it comes from versioned gems (`al_folio_core` and other `al_*` gems) listed in the `Gemfile`.

## Where things live

| What | Where |
| --- | --- |
| About page, bio, profile picture | `_pages/about.md` |
| Publications | `_bibliography/papers.bib` (PDFs in `assets/pdf/`, previews in `assets/img/publication_preview/`) |
| News items | `_news/` |
| Projects | `_projects/` |
| CV (PDF) | `assets/pdf/Adrian_Sauter_CV.pdf` |
| Social links (about page) | `_data/socials.yml` |
| Site settings, features on/off | `_config.yml` |
| Colors and custom styles | `_sass/_custom.scss` |

## Pages that are offline

These pages exist in the repo but are not published (`published: false` in their front matter). Set it to `true` (and add `nav: true` to show it in the menu) to put a page online:

- `_pages/coursework.md`
- `_pages/photography.md`
- `_pages/projects.md` and `_projects/visually_grounded_text_embeddings.md`

News items are only shown in the news lists, not as separate pages (`collections.news.output: false` in `_config.yml`).

## Changing the look

- **Accent color and custom CSS:** edit `_sass/_custom.scss`. It is loaded after the theme, so anything there wins.
- **Layout switches** (fixed navbar/footer, page width, dark mode, ...): `_config.yml`.
- **Changing a theme template:** copy the file from the `al_folio_core` gem to the same path here and edit it. A file here replaces the gem's version.

Files that currently replace a theme file:

| File | Why |
| --- | --- |
| `_layouts/bib.liquid` | Publication buttons with icons, in a custom order, plus a `paper` field |
| `_layouts/about.liquid` | Social icons above the news, centered |
| `_includes/header.liquid` | `cv` link in the navbar that opens the PDF |
| `assets/css/main.scss` | Loads `_sass/_custom.scss` |

## Updating the theme

1. Raise the versions of the `al_*` gems in the `Gemfile` (see the [al-folio releases](https://github.com/alshedivat/al-folio/releases)) and run `bundle update`.
2. Run `bundle exec al-folio upgrade audit` and `bundle exec al-folio upgrade overrides audit`. The second one lists overridden files (table above) whose original changed in the gem, so you can bring those changes over.
3. Open a pull request. The **Visual comparison** workflow screenshots every page before and after (desktop + mobile, light + dark) and lists what looks different.

## Publishing

Pushing to `master` runs the **Deploy site** workflow, which builds the site and publishes it to the `gh-pages` branch.

## Running locally

```bash
docker compose up
```

Then open http://localhost:8080.
