# BioHackrXiv Preprints Index

This repository keeps an overview of published preprints of current, registered, and past
BioHackathon events.

## Order of the commands for OSF preprints

The scripts below are run with `make`. Each step uses the output of the steps before it, so for new
preprints on OSF the logical order is:

1. **New posts.** `make updateFromOSF ARGS="<BH_CODE> <DOI>"`.
2. **Short description.** `make setDescription` makes the `description:` from the abstract in the
   post.
   1. `make findMissingSpaces` writes `feedback/missing-spaces.md` with the spaces that the OSF
      source lost in the abstract; for a new post, Sections A (merged words) and C (after
      punctuation) are the relevant ones.
   2. `make makeMissingSpacesPatch ARGS="--sections=A,C"` writes the fixes of Sections A and C to
      `missing-spaces.patch`, to review and apply with `git apply missing-spaces.patch`.
3. **PDFs and their metadata.**
   1. `make cachePdfs` downloads the PDFs.
   2. `make extractPdfMetadata` reads the event and repository links from the PDFs.
   3. `make updateGit` adds the repository as `git:` to the posts.
4. **Figures.**
   1. `make findMarkdown` finds the Markdown source in the repository.
   2. `make findFigures` finds the figures in it, and checks them against the PDF.
   3. `make exportFigures` copies them to `assets/images/figures/` and `_data/figures.json`.
   4. `make setImage` picks the image of each post.
   5. `make checkPdfFigures` only repeats the check against the PDF, without fetching anything.
5. **Authors.** `make checkAuthors` compares the authors with the PDF and `paper.md`, and adds
   missing ORCIDs.
   Then `make updateAffiliations` adds the affiliations from `paper.md`.
6. **Identifiers from other databases.** It takes days to weeks before new preprints are in them.
   1. `make updateOpenAlex`, `make updateEuropePMC` and `make updateWikidata` add the identifiers.
      They do not depend on each other.
   2. Then `make createQuickstatements` writes the statements that are missing in Wikidata.
7. **Reports.** `make openalexReport` and `make europepmcReport` write the feedback for OpenAlex
   and Europe PMC, and `make affiliationsReport` the feedback about the affiliations.
   `make feedbackReports` writes these and the reports of `make checkAuthors` and
   `make findMissingSpaces` in one go, without changing the posts. It takes no `ARGS`, and needs
   the PDFs of `make cachePdfs`.
8. **Check the website** locally with `make serve`.

## Order of the commands for Zenodo preprints

Support for preprints on Zenodo is not complete yet. For now, the logical order is:

1. **New posts.** `make updateFromZenodo ARGS="<DOI>"`. The post already has `git:` and
   `description:`, so `make updateGit` is not needed.
2. **Short description.** `make setDescription` only reports a `description:` that differs from
   the abstract, as for OSF posts.
   1. `make findMissingSpaces` and
   2. `make makeMissingSpacesPatch ARGS="--sections=A,C"`, both as for OSF preprints.
3. **PDFs and their metadata.**
   1. `make cachePdfs` downloads the PDF of the latest version.
   2. `make extractPdfMetadata` reads the event and repository links from the PDF.
4. **Figures.** The same commands as for OSF preprints, but the Markdown source and the figures
   come from the copy of the source repository in the Zenodo record (the `~contrib/` folder), and
   only from the record of the latest version.
   1. `make findMarkdown`, 2. `make findFigures`, 3. `make exportFigures`, 4. `make setImage`.
5. **Authors.** `make checkAuthors` and `make updateAffiliations`, as for OSF preprints.
6. **Check the website** locally with `make serve`.

The other commands do not work for Zenodo posts yet:

* `updateOpenAlex` and `updateWikidata` only search for BioHackrXiv preprints on OSF, and
  `updateEuropePMC` may find nothing: it is not known yet whether Europe PMC has Zenodo preprints.
  `createQuickstatements` only uses posts with a `wikidata:` line.
* `openalexReport` and `europepmcReport` assume OSF DOIs.

See the Zenodo section of `TODO.md`.

## Scripts

### New preprints from OSF

`scripts/updateFromOSF.py` creates a post in `_posts/` for a BioHackrXiv preprint on OSF. It takes
the tag of the meeting, which must be in `_data/meetings.yml`, and the OSF DOI of the preprint:

```shell
make updateFromOSF ARGS="BH25JP 10.37044/osf.io/jh3m7_v1"
make updateFromOSF ARGS="--dry-run BH25JP 10.37044/osf.io/jh3m7_v1"
```

The metadata comes from the DOI itself, as CSL JSON (content negotiation at `https://doi.org/`).
The post is named `<date the DOI was created>-<OSF id>.markdown`, and has the title, date, meeting
tag, DOI and authors; an author gets an ORCID only when Crossref marks it as authenticated. The
body is the abstract. An existing post is not replaced, unless `--force` is given. This script
replaces `_posts/createPostFromDOI.groovy`, and takes the same arguments.

### New preprints from Zenodo

`scripts/updateFromZenodo.py` creates a post in `_posts/` for a BioHackrXiv preprint on
[Zenodo](https://zenodo.org/), from the [Zenodo API](https://developers.zenodo.org/). It takes the
Zenodo DOI (`10.5281/zenodo.<number>`) of any version of the preprint, or its concept DOI:

```shell
make updateFromZenodo ARGS="10.5281/zenodo.24497647"
make updateFromZenodo ARGS="--dry-run 10.5281/zenodo.24466632"
```

The post is named after the concept record (`<date of version 1>-<concept record>.markdown`), so
its URL stays the same for new versions. The front matter has the title, authors (with ORCID),
`doi:` and `zenodo:` of the latest version, `concept:` with the concept DOI and record, the
repository (`git:`), a `description:`, and a `versions:` list when there is more than one version.
The event tag comes from the `paper.md` in the record. The body is the abstract (the Zenodo
description) as plain text, without HTML, Markdown and citations (`[@key]`). For each post, the
script prints what it could not find or removed, such as authors without ORCID, an event without a
page in `tag/`, or the citations taken out of the abstract. Existing posts are not changed; the
differences with Zenodo are printed instead.

Without DOIs, the script will use all records of the BioHackrXiv community on Zenodo
(`--community`), once that community exists.

### OpenAlex IDs

`scripts/openalex.py` adds the OpenAlex work ID of each preprint to the front matter of the
posts in `_posts/`, as an `openalex:` line (for example `openalex: W7222907300`).

It asks the [OpenAlex API](https://api.openalex.org/) for all works that have a location in the
BioHackrXiv source (`S4306402587`), builds a table of DOI and work ID, and matches the table with the
`doi:` of each post (case-insensitive). Posts that already have an `openalex:` line, or whose DOI is
not in OpenAlex, are left unchanged.

Run it with:

```shell
make updateOpenAlex
```

The script uses only the Python 3 standard library. OpenAlex works without a key, but on a small
shared daily budget; set the optional `OPENALEX_KEY` environment variable to use your own key:

```shell
OPENALEX_KEY=... make updateOpenAlex
```

### Europe PMC identifiers

`scripts/europepmc.py` adds or corrects the `europepmc:` line (for example `europepmc: PPR1343807`)
in the front matter of the posts in `_posts/`.

It asks the [Europe PMC search API](https://europepmc.org/RestfulWebService) for all records with the
publisher `BioHackrXiv` (`PUBLISHER:"BioHackrXiv"`), builds a table of DOI and Europe PMC ID, and
matches the table with the `doi:` of each post (case-insensitive). A post without a `europepmc:` line
gets one. A post with a different ID is not changed by default: it is reported on the standard
output, so the difference can be checked first. Posts that already match, or whose DOI is not in
Europe PMC, are left unchanged.

```shell
make updateEuropePMC
```

After checking the reported posts, add `--update-changed` to also overwrite the differing IDs:

```shell
make updateEuropePMC ARGS=--update-changed
```

The script uses only the Python 3 standard library and needs no key.

### Wikidata IDs

`scripts/wikidata.py` adds the `wikidata:` line (the item ID, for example `wikidata: Q137242577`)
to the front matter of the posts in `_posts/`.

It asks the [Wikidata SPARQL endpoint](https://query.wikidata.org/) for all items with a DOI
(P356) that starts with the BioHackrXiv prefix `10.37044/`, builds a table of DOI and QID, and
matches the table with the `doi:` of each post (case-insensitive, as Wikidata keeps DOIs in upper
case). If several items have the same DOI, the lowest QID is used. As for Europe PMC, a post without
a `wikidata:` line gets one, and a post with a different QID is only reported on the standard output,
unless `--update-changed` is given.

```shell
make updateWikidata
make updateWikidata ARGS=--update-changed
```

The script uses only the Python 3 standard library and needs no key. The query service limits
requests (it may answer with HTTP 429 when it is called more than about once a minute), so wait a
minute before running the script again.

### QuickStatements for Wikidata

`scripts/createQuickstatements.py` creates [QuickStatements](https://quickstatements.toolforge.org/)
(version 2, CSV) that add the identifiers from the posts, and BioHackrXiv as the venue, to Wikidata,
for the posts that have a `wikidata:` line:

* `openalex:` as OpenAlex ID ([P10283](https://www.wikidata.org/wiki/Property:P10283)),
* `europepmc:`, without the `PPR` prefix, as Europe PMC preprint ID
  ([P13529](https://www.wikidata.org/wiki/Property:P13529)), and
* "published in" ([P1433](https://www.wikidata.org/wiki/Property:P1433)) BioHackrXiv, for items that
  do not have that value yet (other P1433 values, such as a meeting, are left alone).

It asks the live Wikidata API (`wbgetentities`) for the statements the items already have, and only
creates a statement where the item has none for that property. Each new statement has a reference with
"reference URL" (S854) the page of the work on index.biohackrxiv.org, "retrieved" (S813) the date of
today, and "stated in" (S248) BioHackrXiv ([Q115450084](https://www.wikidata.org/wiki/Q115450084)).
Where an item already has a different value, nothing is created, and the difference is reported on the
standard output. Case is ignored in the comparison, so `w3133411698` in Wikidata counts as
`W3133411698`.

```shell
make createQuickstatements
make createQuickstatements ARGS="--output other.csv"
```

The CSV (default `quickstatements.csv`) has one row for each statement; load it with "Import
commands" in QuickStatements, choosing the CSV format. Run `make updateOpenAlex`,
`make updateEuropePMC` and `make updateWikidata` first, so the posts are up to date. The live API is
used, not the SPARQL endpoint, because that one can be behind on recent edits, which would make a
statement that was just added look missing.

### QuickStatements for a DOI

`scripts/doiQuickstatements.py` creates [QuickStatements](https://quickstatements.toolforge.org/)
(version 1, one command per line) for one or more given DOIs, also for posts without a `wikidata:`
line:

```shell
make doiQuickstatements ARGS="10.37044/osf.io/km9ux"
make doiQuickstatements ARGS="--qid 10.37044/osf.io/km9ux=Q123456 10.37044/osf.io/km9ux"
```

The item is resolved per DOI, in this order: the `--qid DOI=QID` option, the `wikidata:` line of the
matching post, and a SPARQL lookup of the DOI (P356). When no item has the DOI, the output starts
with the `CREATE` command and creates a new item with `LAST` commands: the title as English label
and with P1476, and the full statement set, which extends
the one of `createQuickstatements` with instance of preprint
([P31](https://www.wikidata.org/wiki/Property:P31) [Q580922](https://www.wikidata.org/wiki/Q580922)),
title ([P1476](https://www.wikidata.org/wiki/Property:P1476)), publication date
([P577](https://www.wikidata.org/wiki/Property:P577)), and the authors: P50 with the name from the
metadata as "object named as" ([P1932](https://www.wikidata.org/wiki/Property:P1932)) qualifier,
where the ORCID of the post resolves to a Wikidata item (via
[P496](https://www.wikidata.org/wiki/Property:P496)), otherwise the author name string
([P2093](https://www.wikidata.org/wiki/Property:P2093)), with an "ORCID iD" (P496) qualifier when
the metadata has the ORCID. For an existing item, only the missing
statements of that set are created; a different existing value (for example a title) is reported and
left alone, and P31 is only added when the item has no classification at all.

The metadata comes from the matching post in `_posts/`; what the post does not have is filled from
the DOI itself, as CSL JSON from doi.org, and referenced with the `https://doi.org/` URL instead of
the post page. The output (default `quickstatements-doi.tsv`) is pasted into QuickStatements as V1
commands. The DOI (P356) queries run against the scholarly next-generation SPARQL endpoint
(`query-scholarly-next.wikidata.org`) first, and against the general one
(`query-next.wikidata.org`) when the first gives no hit, because the data is still split
inconsistently over the endpoints; on rate-limiting, the retries alternate with the classic
endpoint (`query.wikidata.org`), waiting a minute between attempts (up to three rounds per query),
so a run can take a few minutes. The ORCID lookups start at the general next-generation endpoint,
with the classic one as the alternate.

### PDF cache

`scripts/cachePdfs.py` downloads the PDF of each preprint into a local cache, `cache/pdfs/`, for
example for text mining or checking the content of the preprints. The cache is listed in
`.gitignore` and is not part of the git repository.

The identifier is taken from the `doi:` of each post. For OSF preprints it is the OSF identifier
(for example `c8jw6_v1` from `10.37044/osf.io/c8jw6_v1`), and the script asks the
[OSF API](https://developer.osf.io/) for the primary file of that preprint, which is the PDF offered
on the preprint page. For Zenodo preprints it is the record number of the version (for example
`24497647` from `10.5281/zenodo.24497647`), and the script takes `paper.pdf` from the files of the
record (or the only other PDF that is not in `~contrib/`), using the
[Zenodo API](https://developers.zenodo.org/). The PDF is saved as `cache/pdfs/<identifier>.pdf`. A download that is not a PDF is not stored, and is reported as failed.

```shell
make cachePdfs
make cachePdfs ARGS="--delay 2"
```

PDFs that are already in the cache are skipped, so the command can be run again to fetch only the
new preprints, or to retry the failed ones; delete a file from the cache to download it again. The
script pauses one second between preprints (`--delay` changes that) and retries when the server
answers with HTTP 429 or a server error. It prints a summary at the end and exits with a non-zero
status when a download failed. Use `--cache` to store the PDFs in another folder.

The script uses only the Python 3 standard library and needs no key. The first run downloads all
preprints and takes a few minutes.

### PDF metadata and Git repositories

`scripts/extractPdfMetadata.py` reads the front page of each cached PDF (see the PDF cache above) and
writes the metadata it finds to `cache/metadata/<identifier>.json`. Like the PDFs, this cache is not
part of the git repository. For now it holds the links of the "BioHackathon series:" section in the
left column of the front page: the first link is the event, the second link is usually the project
or its GitHub repository.

Those links are annotations in the PDF, so a text conversion does not contain them. The script
therefore runs `pdftohtml -xml` (from [Poppler](https://poppler.freedesktop.org/); install the
`poppler-utils` package) on the first page. That gives every text fragment with its position and its
link, so the script can pick the links in the left column between "BioHackathon series:" and the
"Submitted:" or "License:" heading, and ignore the license and BioHackrXiv.org links. (Pandoc cannot
read PDF, and converting to HTML or Markdown first would lose the column positions that separate the
sidebar from the paper text.) Each JSON file has the `links` (text and URL) and the `repository`: the
second link as an object with its `url`, or `null` when the PDF has no second link.

```shell
make cachePdfs
make extractPdfMetadata
```

`scripts/git.py` then adds the `git:` line (for example
`git: https://github.com/708san/biohackathon-2026-zebraseek-paper`) to the front matter of the
posts in `_posts/`. It matches the OSF identifier from the `doi:` of a post with the JSON files. As
for Europe PMC and Wikidata, a post without a `git:` line gets one, and a post with a different
URL is only reported on the standard output, unless `--update-changed` is given.

```shell
make updateGit
make updateGit ARGS=--update-changed
```

A second link is only used when it is a GitHub or GitLab URL (`https://github.com/<owner>/<repo>`
or `https://gitlab.com/<group>/<project>`, with optional subfolder). A trailing `/` or `.git` is removed, and `http://` and `www.` are changed to
`https://`. Posts whose second link is something else (Discord, an unfilled template
placeholder, or only an organization) are listed as skipped, and posts whose PDF has no second link
are left unchanged. The script uses only the Python 3 standard library.

### Markdown source of the preprints

`scripts/findMarkdown.py` looks in the repository of each preprint (the `repository` in
`cache/metadata/<identifier>.json`) for the Markdown source of the paper. It makes a shallow clone
without the file contents (this needs `git`, but no API key and has no API rate limit), and lists the
files named `paper.md`. The file can be in the root folder or in a subfolder, and a repository can
have more than one. If the repository URL points to a folder (`.../tree/<branch>/<folder>`), that
folder is searched first.

Each candidate is confirmed with the YAML header of the file, which must match what is known
already:

* `title` is the title of the post in `_posts/` (matched on the DOI), and
* `biohackathon_url` is the first link of the PDF, the event.

URLs are compared without the scheme, `www.` and trailing slashes, and titles without differences
in case, punctuation and spacing. The result is added to the JSON file as `markdown`:

```json
"markdown": {
  "path": "paper/paper.md",
  "url": "https://github.com/<owner>/<repo>/blob/<commit>/paper/paper.md",
  "commit": "<commit>",
  "alternatives": ["other/paper.md"]
}
```

`alternatives` is only present when more than one `paper.md` matches; the file closest to the root
folder is the main one. `markdown` is `null` when the repository was searched but no `paper.md`
matches (for example because the file has no `biohackathon_url`), and is left out when the
repository could not be cloned, so a next run tries again. Preprints that already have `markdown`
are skipped, unless `--force` is given. Running `make extractPdfMetadata` again keeps the value.

For preprints on Zenodo (the identifier is the record number, for example `24497647`), the git
repository is not used: the Zenodo record has a copy of it in its `~contrib/` folder, so `paper.md`
is taken from the record, without the checks of the title and event. This is only done for the
record of the latest version; an older version is skipped with a message. The files of a record
cannot change, so the record number takes the place of the commit:

```json
"markdown": {
  "source": "zenodo",
  "record": "24497647",
  "path": "~contrib/paper.md",
  "url": "https://zenodo.org/records/24497647/files/~contrib/paper.md",
  "commit": null
}
```

`findFigures.py` and `exportFigures.py` then read `paper.md` and the images from the same record.

```shell
make findMarkdown
make findMarkdown ARGS="--force"
make findMarkdown ARGS="24jst"
```

Like the other scripts, it uses only the Python 3 standard library.

### Figures of the preprints

`scripts/findFigures.py` reads the `paper.md` found by `findMarkdown.py`, at the recorded commit, and
adds a list `figures` to the `markdown` object in `cache/metadata/<identifier>.json`, in the order
of the paper. It finds the Markdown images (`![caption](path){#fig:label}`), also when the caption
spans lines or contains brackets, and ignores images in code blocks and comments.

```json
"figures": [{
  "source": "./figures/overview.png",
  "path": "paper/figures/overview.png",
  "url": "https://github.com/<owner>/<repo>/blob/<commit>/paper/figures/overview.png",
  "caption": "Overview of the workflow",
  "label": "fig:overview"
}]
```

* `source` is the path as written in `paper.md`; `path` is the path of the image in the repository
  (resolved from the folder of `paper.md`, or from the root of the repository for a leading `/`)
  and `url` its address at the commit. If the image is not in the repository, `path` is `null`, and
  either `remote` is `true` (the source is a web address, which is then the `url`) or `missing` is
  `true` (the file does not exist at this commit).
* `caption` is the text between the brackets, as Markdown, with white space collapsed. If that is
  empty or generic (`Figure 1`, `image`, the file name), the paragraph right after the image that
  starts with `Figure N:` is used instead, and `caption_source` is `text`.
* `label` is the Pandoc identifier or the LaTeX `\label{...}` in the caption, if there is one.

LaTeX `figure` environments (often used for tables) and HTML `<img>` tags are not recognized. A
preprint without images gets an empty list. As for `markdown`, preprints that already have `figures`
are skipped unless `--force` is given, and a repository that cannot be fetched is retried by the next
run. Running `make findMarkdown` again keeps the figures when the file and commit are the same.

```shell
make findFigures
make findFigures ARGS="--force"
make findFigures ARGS="24jst"
```

### Checking the figures against the PDF

The Markdown in the git repository is not necessarily the version that was submitted to BioHackrXiv,
and the PDF is leading. `scripts/checkPdfFigures.py` compares the cached PDF (see the PDF cache above)
with the `markdown.figures` of `cache/metadata/<identifier>.json` (see above), using Poppler's
`pdftotext` and `pdfimages`:

* Each figure gets `in_pdf`: `true` when its caption is in the text of the PDF, `false` when not, and
  `null` when the caption is too short or generic to tell (`Figure 1`). Captions are compared without
  Markdown, case, punctuation, hyphenation and line breaks, and only up to the first citation or
  formula, because the PDF shows those differently.
* The title of the post must be on the first page of the PDF (`title_in_pdf`).
* `images` is the number of different raster images in the PDF, without the BioHackrXiv logo of every
  page. Figures drawn as vector graphics are not counted, so fewer images than figures is normal; more
  images than figures means that the Markdown misses some.

The summary is added to the `markdown` object, with a `status` that is `match` (all captions that can
be checked are found, and the title is on the first page), `partial` (at least half of the captions)
or `mismatch`:

```json
"pdf": {"status": "match", "title_in_pdf": true, "images": 3, "captions_checked": 3, "captions_found": 3}
```

The script lists the preprints that are not a `match`, or that have more images in the PDF than
figures in the Markdown, so the Markdown (and therefore the figure metadata) can be checked by hand.
With `--verbose` it also lists the figures whose caption is not in the PDF. The check is quick and
always runs again. `make findFigures` runs the same check right after it has found the figures of a
preprint, and reports the preprints that do not match on the standard output; `make checkPdfFigures`
repeats the check for all preprints without fetching anything. `make findMarkdown` keeps the `figures` and
`pdf` values when the file and commit are the same.

```shell
make checkPdfFigures
make checkPdfFigures ARGS=--verbose
make checkPdfFigures ARGS="24jst"
```

A caption that is only part of the image itself is not in the text of the PDF, so a `false` points to
a difference to look at, not to a proof of one.

### Figures on the preprint pages

`scripts/exportFigures.py` copies the figures of the preprints that match their PDF to
`assets/images/figures/<identifier>/` (one folder per preprint) and writes the list with the captions
to `_data/figures.json`, which `_layouts/post.html` uses to show a "Figures" section below the text of
the preprint. Unlike `cache/`, both are part of the git repository.

A figure is exported when the `markdown.pdf.status` of its preprint is `match` and the caption of the
figure itself is found in the PDF (`in_pdf` is `true`); see the check above. The images are taken from
the git repository at the commit in the metadata, or downloaded when the Markdown uses a web address.
Only PNG, JPEG, GIF, WebP and SVG files are used, as browsers cannot show PDF or TIFF images; the
others are listed on the standard output. The captions are the Markdown captions, without citations
and HTML. The layout shows the images as panels, three in a row (two on narrow screens, one on very
narrow ones), scaled with CSS, each linking to the full image; long captions are shortened and expand
when clicked.

```json
{"kxqb7_v1": {"commit": "<commit>",
              "figures": [{"file": "assets/images/figures/kxqb7_v1/overview.png",
                           "caption": "Overview of the workflow", "label": "fig:overview"}]}}
```

For a preprint on Zenodo, the images come from the Zenodo record, and only the record that is the
`doi:` of a post (the latest version) is exported. When a post moves to a newer version, the
figures of the older record are removed.

Preprints that are no longer eligible are removed from the list and their folder is deleted. A
preprint is not fetched again when its commit and files have not changed, unless `--force` is given.

```shell
make findFigures        # and thereby the check against the PDF
make exportFigures
make exportFigures ARGS=--force
```

### Image of a preprint

`scripts/setImage.py` adds an `image:` line to the front matter of the posts that have exported
figures (see above), so only preprints with a figure that matches the PDF get one. The home page shows
that image next to the title of the preprint. From the figures of a preprint it picks the one with the
most color: the colorfulness of Hasler and Süsstrunk is measured on a 64 × 64 pixel version of the
image made with ImageMagick, so grey diagrams and screenshots on a white background score low. Images
less than 400 pixels wide are only used when there is no larger one, and SVG files are skipped. The
value is the path of the original image:

```yaml
image: /assets/images/figures/kxqb7_v1/overview.png
```

As for the `git:` line, a post without an `image:` line gets one, and a post with a different one is
only reported, unless `--update-changed` is given.

```shell
make setImage
make setImage ARGS=--update-changed
```

### Authors of a preprint

`scripts/checkAuthors.py` compares the authors of each post with the PDF of its `doi:` in
`cache/pdfs/`, and with the `authors:` in the YAML header of the Markdown source (`paper.md`), when
`findMarkdown.py` found it. The PDF metadata has no authors, so they are read from the first page
(with `pdftohtml -xml`, as `extractPdfMetadata.py` does): the bold names below the title, with the
ORCID links on the names and the ORCID icons. `paper.md` comes from the git repository at the
commit in the metadata, or from the Zenodo record, and is kept in `cache/markdown/`.

It reports, per post:

* authors that are only in the post or only in the PDF, names that differ, and a different order
  (names are compared without case, accents and punctuation);
* ORCIDs that differ between the post and the PDF, and ORCIDs that are not valid (format or check
  digit; some PDFs have `0000-0000-0000-0000`);
* the same differences between the PDF and `paper.md`.

An author without an ORCID in the post gets the ORCID of the same author in the PDF, or else in
`paper.md`. An ORCID is not added when other posts have it for someone with another family name
(a `paper.md` can have the ORCID of a co-author by mistake), or when another author of the post
has it; these cases are reported. All other differences are only reported, unless
`--update-changed` is given: then the author list of the post is replaced with that of the PDF.
The names are then taken from `paper.md` when it has as many authors as the PDF, because some PDFs
miss letters that their font does not have (for example "Seró" as "Ser").

The findings that are left are also written to `feedback/biohackrxiv.md`, a report for the
BioHackrXiv team grouped by kind (invalid and differing ORCIDs, missing authors, names, order, and
differences with `paper.md`), shown on the website as `/feedback/biohackrxiv.html`. The report is
only written when all posts are checked, and leaves out unlisted posts.

```shell
make checkAuthors
make checkAuthors ARGS="--dry-run"
make checkAuthors ARGS="--no-markdown jh3m7_v1"
make checkAuthors ARGS="--update-changed 8qdse"
```

### Affiliations of the authors

`scripts/updateAffiliations.py` adds the affiliations of the authors to the posts, from the
`authors:` and `affiliations:` in the YAML header of the Markdown source (`paper.md`), when
`findMarkdown.py` found it. The posts use the same form and numbers as `paper.md`:

```yaml
authors:
  - name: Egon Willighagen
    orcid: 0000-0001-7542-0286
    affiliation: 12
affiliations:
  - index: 12
    name: "Dept of Translational Genomics, NUTRIM, FHML, Maastricht University, Maastricht, The Netherlands"
    ror: "02jz4aj89"
```

The `affiliation:` value of an author can be written with or without square brackets
(`affiliation: 12` or `affiliation: [12]`), as a comma-separated list (`affiliation: 12, 13`), or
as a list with one number per line; all forms are read the same.

Authors are matched on the name, then on the ORCID, and then on the family name and first initial;
the order does not matter. An author that cannot be matched gets no affiliation and is reported, as
are authors without affiliation, numbers that are not in the list, and ROR identifiers that are not
valid. Whether a ROR identifier belongs to the name next to it is not checked. A post that already
has other affiliations is only reported, unless `--update-changed` is given.

```shell
make updateAffiliations
make updateAffiliations ARGS="--dry-run dsgnw_v1"
python3 scripts/updateAffiliations.py --dry-run --json dsgnw_v1
```

The [API](https://index.biohackrxiv.org/api/) gives each author their affiliations.

`scripts/affiliationsReport.py` compares the affiliations in the posts with the PDFs in
`cache/pdfs/`, and the names with the ROR identifiers next to them with the
[ROR registry](https://ror.org) (kept in `cache/ror/`). It writes `feedback/affiliations.md`, shown
on the website as `/feedback/affiliations.html`: affiliations that differ, authors without
affiliation, ROR identifiers that may be of another organization, notes and markup in the list of
affiliations, and affiliations that no author has. The findings must be checked by hand; no post is
changed. The report is only written when all posts are checked, and leaves out unlisted posts.

```shell
make affiliationsReport
make affiliationsReport ARGS="--no-ror"
python3 scripts/affiliationsReport.py 8qeh5_v1
```

### Short description of a preprint

`scripts/setDescription.py` adds a `description:` line to the front matter of the posts. The body of a
post is the whole abstract, but search engines and social media show only about 120 to 160 characters.
jekyll-seo-tag uses the `description:` for the meta description, `og:description` and
`twitter:description`. The script takes the start of the abstract (without Markdown, HTML and Liquid),
cuts it after a sentence when that gives at least 70 characters, and otherwise at a word with an
ellipsis, in at most 160 characters. The abstract, and the JSON-LD description of the article (which
has the whole abstract), do not change.

```yaml
description: "In this paper we present the work executed on BioHackrXiv during the international ELIXIR BioHackathon in Barcelona, Spain, 2021."
```

As for the `git:` line, a post without a `description:` line gets one, and a post with a different one
is only reported, unless `--update-changed` is given. That means a `description:` written by hand is
kept by default.

```shell
make setDescription
make setDescription ARGS=--update-changed
```

### Missing spaces in the text of a preprint

The metadata that OSF returns for the abstract sometimes lost the spaces between words, and those
merged words ended up in the `description:` and the abstract of the posts (for example "toan" for
"to an"). `scripts/findMissingSpaces.py` finds them and writes the proposals to
`feedback/missing-spaces.md`, a report to review by hand. It never changes the posts.

A token is only proposed when it is not a dictionary word (`/usr/share/dict/american-english`, plus
a list of domain terms and brand names in the script), but it splits into dictionary words that
each occur at least twice as separate words in the corpus of all posts. Splitting into suffixes and
prefixes that only look like words ("-able", "de-", "meta-", ...) is not proposed. The report has
four sections:

* **A. Merged lowercase words**: the proposed split, with the file, whether it is in the
  `description:` or the abstract, and the surrounding text. Mostly genuine; some fixes need the
  space moved instead of inserted ("forwork flow" is "for workflow"), and an occasional whole word
  was lost, not only the space ("orderunderstand" is "order to understand").
* **B1. camelCase starting lowercase**: for example "increasingFAIR" for "increasing FAIR". Mostly
  genuine, but package and tool names (for example `mzTab`, `paRao`) are also listed.
* **B2. camelCase starting uppercase**: mostly brand names written as one word (PubMed, LinkML);
  only the BioHackathonEurope-like merges need a fix, and those need a local dictionary of names.
* **C. Missing space after punctuation**: for example "event.The" and "scientists,clinicians",
  from the same OSF problem.

The report is rewritten from scratch on every run, so edits to it are lost. After reviewing, apply
the accepted fixes to the posts by hand, or generate a patch with `scripts/makeMissingSpacesPatch.py`,
which inserts the spaces of the section A, B1 and C findings into a unified diff
(`missing-spaces.patch`, apply with `git apply missing-spaces.patch`). It masks the same regions as
the report, and never changes the dotted names in `DOTTED_ALLOW` (for example
"de.NBI"). Which sections are patched can be chosen positionally or with
`--sections` (`B` is a synonym of `B1`); section B2
is never patched, as those are usually brand names; use `--only` to patch selected tokens of any
section, and `--skip` to leave tokens out. Then run the first command again to confirm that the
sections are empty. The optional argument of the first command is the minimum number of times each
part of a split must occur in the corpus (default 2):

```shell
make findMissingSpaces
make findMissingSpaces ARGS=3
make makeMissingSpacesPatch
make makeMissingSpacesPatch ARGS="--sections=A,C"
make makeMissingSpacesPatch ARGS="--only=biocypher,biohackathoneurope"
make makeMissingSpacesPatch ARGS="--skip=mztab,parao C"
```
