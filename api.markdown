---
layout: page
title: API
permalink: /api/
---

The metadata of all preprints in this index is available as static JSON files. They are
regenerated each time the website is updated. There is no rate limit and no API key.

## List of preprints

[`/api/v1/listArticles.json`](/api/v1/listArticles.json) lists all preprints, oldest first:

```json
{
  "api_version": "1",
  "count": 175,
  "articles": [
    {
      "id": "8qdse",
      "doi": "10.37044/osf.io/8qdse",
      "title": "Data validation and schema interoperability",
      "date": "2020-04-07",
      "url": "https://index.biohackrxiv.org/api/v1/articles/8qdse.json"
    }
  ]
}
```

* `id`: the OSF identifier of the preprint, without the version suffix (`_v1`, `_v2`, ...)
* `doi`: the DOI of the version shown on this website (the latest version)
* `date`: the date of the earliest version (YYYY-MM-DD)
* `url`: the address of the full metadata of the preprint

## One preprint

`/api/v1/articles/<id>.json` gives all metadata of one preprint, for example
[`/api/v1/articles/8qdse.json`](/api/v1/articles/8qdse.json). The address does not change when a
new version of the preprint is posted. Besides the fields of the list, it has:

* `html_url`, `doi_url` and `pdf_url`: the page on this website, the DOI as a link, and the PDF
* `description`: a short summary of the abstract
* `authors`: a list with the `name` and, when known, the `orcid` and `affiliations` of each author;
  an affiliation has a `name` and, when known, a `ror` ([ROR](https://ror.org/) identifier)
* `tags`: the tags of the preprint, such as the BioHackathon
* `relations`: works that the preprint cites, each with a `doi` and a `type` (`cites`, or a
  [CiTO](https://sparontologies.github.io/cito/current/cito.html) property such as `usesMethodIn`)
* `molecules`: InChIKeys of the molecules the preprint is about
* `identifiers`: the `europepmc`, `openalex` and `wikidata` identifiers (`null` when unknown)
* `git`: the source repository of the preprint
* `image` and `figures`: the image shown on the home page and the figures with their captions
* `versions`: only for preprints with more than one version, oldest first: per version the
  `version` number, `doi`, `date` and `europepmc` ID, plus the fields that differ from the
  latest version (such as an older `title`, or an `openalex` ID when that version has its own work)
* `concept`: only when known, the DOI without version suffix and its identifiers

Fields without a value are `null` or an empty list, except `versions` and `concept`, which are
left out.

## List of authors

[`/api/v1/listAuthors.json`](/api/v1/listAuthors.json) lists the authors that have an
[ORCID](https://orcid.org/) identifier in at least one preprint, each with their preprints. Authors
without an ORCID are not in this list.

```json
{
  "api_version": "1",
  "count": 827,
  "authors": [
    {
      "orcid": "0000-0002-1509-4981",
      "name": "Matúš Kalaš",
      "preprints": [
        {
          "id": "79kje",
          "doi": "10.37044/osf.io/79kje",
          "title": "An evaluation of EDAM coverage in the Tools Ecosystem and prototype integration of Galaxy and WorkflowHub systems"
        }
      ]
    }
  ]
}
```

* `orcid`: the ORCID identifier, without `https://orcid.org/`
* `name`: the name of the author; when the preprints spell it differently, the spelling used most
  often (and on a tie, the one of the latest preprint)
* `preprints`: the `id`, `doi` and `title` of the preprints of the author, as in the list of
  preprints and in the same order (oldest first)

The authors are sorted by name, as written (so by first name), without case and accents.
